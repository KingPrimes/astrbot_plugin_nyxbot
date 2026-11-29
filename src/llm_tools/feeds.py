"""新闻、活动和游戏内商城 / News, announcements and the in-game market."""
from __future__ import annotations

from collections.abc import Iterable

from astrbot.api.event import AstrMessageEvent

from ..model.world_state.event import Event
from ..service.world_state import WorldStateService
from .common import page_result, tool


def _localized(values: Iterable[tuple[str, str]]) -> str:
    """优先简中，其次繁中、英语和原文 / Prefer Chinese, then English and available text."""
    choices = {language: text for language, text in values if text}
    return next((choices[lang] for lang in ("zh", "tc", "zh_tw", "en") if lang in choices),
                next(iter(choices.values()), ""))


def _announcement(entry: Event) -> dict[str, object]:
    return {
        "标题": _localized((m.language_code.value if m.language_code else "", m.message or "") for m in entry.messages),
        "链接": _localized((link.language_code, link.link) for link in entry.links) or entry.prop,
        "发布": entry.date, "活动开始": entry.event_start_date, "活动结束": entry.event_end_date,
    }


@tool
async def news(self: object, event: AstrMessageEvent, page: int = 1) -> str:
    """查看 Warframe 游戏内新闻、社区消息及原文链接，按发布时间倒序 / In-game news.

    Args:
        page (int): 新闻页码，从 1 开始。
    """
    return page_result([_announcement(e) for e in await WorldStateService.get_news()], page)


@tool
async def event_announcements(self: object, event: AstrMessageEvent, page: int = 1) -> str:
    """查看 Warframe 新闻中标注活动起止时间的公告与链接 / Dated event announcements.

    Args:
        page (int): 公告页码，从 1 开始；未标注活动日期的公告可用新闻工具查询。
    """
    events = await WorldStateService.get_news()
    return page_result([_announcement(e) for e in events if e.event_start_date or e.event_end_date], page)


@tool
async def flash_sales(self: object, event: AstrMessageEvent, page: int = 1) -> str:
    """查询 Warframe 商城当前生效的限时价格、买赠和展示规则 / Active in-game flash sales.

    Args:
        page (int): 商品页码，从 1 开始。premium_override 为白金价，regular_override 为现金价。
    """
    return page_result(await WorldStateService.get_flash_sales(), page)


@tool
async def market_home(self: object, event: AstrMessageEvent, category: str = "", page: int = 1) -> str:
    """查询 Warframe 游戏内商城首页分区及各货架的商品 / Market landing page.

    Args:
        category (str): 留空列出分区及数量，再填返回的分区标识（如 SALE 或 NEW）查看商品。
        page (int): 页码，从 1 开始。
    """
    categories = await WorldStateService.get_market_home()
    shelves: dict[str, list[str]] = {}
    for shelf in categories:
        shelves.setdefault(shelf.category_name or shelf.name or "其他", []).extend(shelf.items)
    key = category.strip()
    if not key:
        return page_result([{"分区": k, "商品数": len(v)} for k, v in shelves.items()], page)
    key = next((name for name in shelves if name.casefold() == key.casefold()), key)
    if key not in shelves:
        return f"找不到分区 {category}。可用分区：{'、'.join(shelves) or '暂无'}"
    return page_result(shelves[key], page, category=key)
