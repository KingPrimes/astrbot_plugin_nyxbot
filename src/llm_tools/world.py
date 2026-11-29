"""公开世界状态指令的文本查询 / Text tools for public WorldState commands."""
from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable
from functools import partial

from astrbot.api.event import AstrMessageEvent

from ...registry import command_prefix
from ..help.catalog import build_help_sections
from ..help.dispatch import COMMAND_HANDLERS
from ..render.card_descent import descent_rewards
from ..service.arbitration import ArbitrationService
from ..service.world_state import WorldStateService as WS
from ..util.query_diagnostics import report_query_issue
from ..wenum.fissure_type import FissureTypeEnum
from ..wenum.world_state.syndicate import SyndicateEnum
from .common import command_tool, page_result, result


def _register_query(name: str, command: str, description: str, fetch: Callable[[], Awaitable[object]]) -> None:
    """每条公开查询生成一个独立工具 / Register each query as an individually selectable tool."""
    async def query(self: object, event: AstrMessageEvent, page: int = 1) -> str:
        data = await fetch()
        if isinstance(data, list):
            return page_result(data, page)
        return result(data) if data is not None else "暂无数据。"

    query.__name__ = name
    query.__doc__ = f"Warframe {description}\n\nArgs:\n    page (int): 列表页码，从 1 开始，默认首页。"
    command_tool(COMMAND_HANDLERS[command][1])(query)


async def _bounties(syndicate: SyndicateEnum) -> list[dict[str, object]]:
    mission = await WS.get_syndicate_mission(syndicate)
    return [{"expiry": mission.expiry, "job": job} for job in mission.jobs] if mission else []


async def _arbitration() -> object:
    entry = await ArbitrationService.get_arbitration()
    return await ArbitrationService.to_views([entry]) if entry else []


async def _arbitration_schedule() -> object:
    return await ArbitrationService.to_views(await ArbitrationService.get_arbitration_list())


_QUERIES = (
    ("alerts", "警报", "警报任务与奖励 / Alerts", WS.get_alerts),
    ("sorties", "突击", "每日突击的任务、阵营与限制 / Sorties", WS.get_sorties),
    ("archon_hunt", "执刑官猎杀", "本周执刑官猎杀 / Archon hunt", WS.get_lite_sortie),
    ("fissures", "裂隙", "普通虚空裂隙 / Void fissures", partial(WS.get_fissures, FissureTypeEnum.ACTIVE_MISSION)),
    ("steel_fissures", "钢铁裂隙", "钢铁裂隙 / Steel fissures", partial(WS.get_fissures, FissureTypeEnum.STEEL_PATH)),
    ("void_storms", "九重天裂隙", "九重天裂隙 / Void storms", partial(WS.get_fissures, FissureTypeEnum.VOID_STORMS)),
    ("invasions", "入侵", "当前入侵的节点与双方奖励 / Invasions", WS.get_invasions),
    ("daily_deals", "每日特惠", "达尔沃每日特惠 / Darvo deals", WS.get_daily_deals),
    ("nightwave", "电波", "午夜电波挑战与声望 / Nightwave", WS.get_season_info),
    ("conquests", "科研", "深层和时光科研的任务、变量和风险 / Archimedea", WS.get_conquests),
    ("clan_vault", "氏族金库", "氏族金库加成地区与分档奖励 / Clan vault", WS.get_weekly_vault_bonus_rewards),
    ("cetus_bounties", "希图斯", "希图斯赏金 / Cetus bounties", partial(_bounties, SyndicateEnum.CetusSyndicate)),
    ("entrati_bounties", "英择谛", "英择谛赏金 / Entrati bounties", partial(_bounties, SyndicateEnum.EntratiSyndicate)),
    ("solaris_bounties", "索拉里斯", "金星赏金 / Solaris bounties", partial(_bounties, SyndicateEnum.SolarisSyndicate)),
    ("arbitration", "仲裁", "当前仲裁 / Current arbitration", _arbitration),
    ("arbitration_schedule", "仲裁表", "推荐的未来仲裁与评级 / Arbitration schedule", _arbitration_schedule),
)

for _name, _command, _description, _fetch in _QUERIES:
    _register_query(_name, _command, _description, _fetch)


@command_tool("wf_cycle")
async def cycles(self: object, event: AstrMessageEvent) -> str:
    """查询 Warframe 五个平原的当前阶段和剩余时间 / Open-world cycles."""
    locations = ("地球", "希图斯", "奥布山谷", "扎里曼", "魔胎之境")
    values = await asyncio.gather(
        WS.get_earth_cycle(), WS.get_cetus_cycle(), WS.get_vallis_cycle(), WS.get_zariman_cycle(),
        WS.get_cambion_cycle(), return_exceptions=True,
    )
    has_data = any(cycle is not None and not isinstance(cycle, BaseException) for cycle in values)
    for name, cycle in zip(locations, values, strict=True):
        if isinstance(cycle, asyncio.CancelledError):
            raise cycle
        if isinstance(cycle, Exception):
            report_query_issue("cycle_unavailable", f"{name}周期查询失败。", partial=has_data)
    return result({
        name: {"状态": getattr(cycle, "state", None) or getattr(cycle, "active", None), "剩余": cycle.time_left}
        if cycle is not None and not isinstance(cycle, BaseException) else None
        for name, cycle in zip(locations, values, strict=True)
    })


@command_tool("wf_duviri")
async def duviri(self: object, event: AstrMessageEvent) -> str:
    """查询 Warframe 双衍王境情绪与普通、钢铁之路轮换奖励 / Duviri rotation."""
    cycle = await WS.get_duviri_cycle()
    return result({"状态": cycle.state, "剩余": cycle.time_left, "奖励": cycle.choices}) if cycle else "暂无轮换数据。"


@command_tool("wf_steel_path")
async def steel_path(self: object, event: AstrMessageEvent) -> str:
    """查询 Warframe 钢铁之路本周、下周和常驻商品的钢铁精华价格 / Steel Path offerings."""
    shop = await WS.get_steel_path()
    if shop is None:
        return "暂无钢铁之路数据。"
    return result({
        "剩余": shop.remaining, "价格单位": "钢铁精华", "常驻": dict(shop.evergreens),
        "本周": shop.current_reward._asdict() if shop.current_reward else None,
        "下周": shop.next_reward._asdict() if shop.next_reward else None,
    })


@command_tool("wf_void_trader")
async def void_trader(self: object, event: AstrMessageEvent, page: int = 1) -> str:
    """查询 Warframe 虚空商人（奸商）的位置、排期与商品 / Baro Ki'Teer.

    Args:
        page (int): 商品页码，从 1 开始。
    """
    trader = await WS.get_void_trader()
    if not trader:
        return "暂无虚空商人数据。"
    return page_result(trader.manifest, page, node=trader.node, activation=trader.activation, expiry=trader.expiry)


@command_tool("wf_prime_vault_trader")
async def varzia(self: object, event: AstrMessageEvent, page: int = 1) -> str:
    """查询 Warframe 火星集市瓦奇娅的限定和常驻商品 / Prime Resurgence.

    Args:
        page (int): 商品页码，从 1 开始。先列本期商品，其次常驻。
    """
    trader = await WS.get_prime_vault_trader()
    if not trader:
        return "暂无火星集市数据。"
    rows = [{"货架": label, "商品": item} for label, stock in
            (("本期", trader.manifest), ("常驻", trader.evergreen_manifest)) for item in stock]
    return page_result(rows, page, node=trader.node, expiry=trader.expiry)


@command_tool("wf_calendar_1999")
async def calendar(self: object, event: AstrMessageEvent, page: int = 1) -> str:
    """查询 Warframe 1999 日历的月、日、挑战和奖励 / 1999 calendar.

    Args:
        page (int): 日历页码，从 1 开始。
    """
    seasons = await WS.get_known_calendar_seasons()
    rows = [{"season": s.season, "year": s.year_iteration, "day": day} for s in seasons for day in s.days]
    return page_result(rows, page)


@command_tool("wf_descent")
async def descendia(self: object, event: AstrMessageEvent) -> str:
    """查询 Warframe 沉沦之地排期、楼层奖励和奖池 / Descendia schedule and rewards."""
    descent = await WS.get_descent()
    return result({"排期剩余": descent.time_left if descent else None, **descent_rewards()})


@command_tool("wf_help")
async def help_commands(self: object, event: AstrMessageEvent) -> str:
    """列出 Warframe 助手的玩家指令、用途和参数 / Player command help."""
    return result([{"用法": entry.usage, "说明": entry.description, "参数": entry.arg_hint}
                   for section in build_help_sections(command_prefix) for entry in section.entries
                   if entry.command not in {"更新仲裁", "更新分级"}])
