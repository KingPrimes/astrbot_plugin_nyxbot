"""Market ducats service / 杜卡币服务

镜像 Java: MarketDucatsUtils
"""
from __future__ import annotations

from collections.abc import Callable

from astrbot.api import logger

from ..api.api import WF_MARKET_DUCATS
from ..model.market import DucatItem, Ducats
from ..model.orders_items import OrdersItems
from ..util import async_cached, fetch_json, market_cache
from ..util.query_diagnostics import report_query_issue


class MarketDucatsService:
    """杜卡币查询服务。"""

    @classmethod
    async def get_ducats_data(cls) -> Ducats | None:
        """获取杜卡币原始数据 — 镜像 Java getDucats()。

        Returns:
            Ducats 模型实例，失败时返回 None。
        """
        try:
            resp = await async_cached(
                "ducats",
                lambda: fetch_json(WF_MARKET_DUCATS),
                market_cache,
            )
        except Exception:
            logger.warning("获取 Ducats 数据失败")
            report_query_issue("ducats_unavailable", "Warframe.Market 杜卡德行情请求失败。")
            return None

        payload = resp.get("payload") if isinstance(resp, dict) and not resp.get("error") else None
        if not isinstance(payload, dict) or not any(k in payload for k in ("previous_day", "previous_hour")):
            report_query_issue("ducats_unavailable", "Warframe.Market 未返回有效的杜卡德行情。")
            return None
        if "previous_day" not in payload or "previous_hour" not in payload:
            report_query_issue("ducats_partial", "杜卡德日榜或小时榜缺失，仅返回已有榜单。", partial=True)
        try:
            return Ducats(**resp)
        except Exception as e:
            logger.warning(f"解析 Ducats 数据失败: {e}")
            report_query_issue("invalid_ducats", "Warframe.Market 杜卡德行情格式无法解析。")
            return None

    @classmethod
    def _get_gold_dump(cls, items: list[DucatItem]) -> list[DucatItem]:
        """筛选金垃圾 — 镜像 Java getGodDump(): ducats == 100"""
        return sorted(
            [d for d in items if d.ducats is not None and d.ducats == 100],
            key=lambda d: d.ducats_per_platinum_wa or 0,
            reverse=True,
        )[:10]

    @classmethod
    def _get_silver_dump(cls, items: list[DucatItem]) -> list[DucatItem]:
        """筛选银垃圾 — 镜像 Java getSilverDump(): 45 <= ducats < 100"""
        return sorted(
            [d for d in items if d.ducats is not None and 45 <= d.ducats < 100],
            key=lambda d: d.ducats_per_platinum_wa or 0,
            reverse=True,
        )[:10]

    @classmethod
    async def _resolve_ducat_item_names(cls, items: list[DucatItem]) -> None:
        """从本地 OrdersItems 表解析物品名称 — 镜像 Java peek(d -> d.setItem(...))

        批量查询避免 N+1 问题。
        """
        item_ids = {d.item for d in items if d.item}
        if not item_ids:
            return
        db_items = await OrdersItems.filter(id__in=list(item_ids)).all()
        name_map: dict[str, str] = {
            oi.id: oi.name for oi in db_items if oi.name
        }
        for d in items:
            if d.item:
                d.item_name = name_map.get(d.item, d.item)

    @classmethod
    async def _get_dump(
        cls,
        dump_fn: Callable[[list[DucatItem]], list[DucatItem]],
    ) -> tuple[list[DucatItem], list[DucatItem]]:
        """公共获取方法 — 消除 get_gold_dump / get_silver_dump 重复结构。"""
        ducats = await cls.get_ducats_data()
        if ducats is None or ducats.payload is None:
            return [], []
        day_items = dump_fn(ducats.payload.previous_day)
        hour_items = dump_fn(ducats.payload.previous_hour)
        await cls._resolve_ducat_item_names(day_items)
        await cls._resolve_ducat_item_names(hour_items)
        return day_items, hour_items

    @classmethod
    async def get_gold_dump(cls) -> tuple[list[DucatItem], list[DucatItem]]:
        """获取金垃圾数据 — 返回 (day_items, hour_items)。"""
        return await cls._get_dump(cls._get_gold_dump)

    @classmethod
    async def get_silver_dump(cls) -> tuple[list[DucatItem], list[DucatItem]]:
        """获取银垃圾数据 — 返回 (day_items, hour_items)。"""
        return await cls._get_dump(cls._get_silver_dump)
