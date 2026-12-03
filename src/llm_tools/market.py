"""市场、遗物与紫卡的文本工具 / Market, relic and Riven text tools."""
from __future__ import annotations

import asyncio
from base64 import b64decode
from io import BytesIO

from PIL import Image

import astrbot.api.message_components as Comp
from astrbot.api.event import AstrMessageEvent

from ..commands.wf_market_orders import _parse_params
from ..commands.wf_market_riven import _split_riven_args
from ..commands.wf_relics import _tier_only
from ..markdown.market_orders import format_orders_markdown
from ..model.market.whisper import WhisperEntry
from ..service import whisper as whisper_service
from ..service.market import MarketService
from ..service.market_ducats import MarketDucatsService
from ..service.market_orders import MarketOrdersService
from ..service.market_riven import MarketRivenService
from ..service.relics import RelicsService
from ..service.riven_analyse import RivenAnalyseService
from ..service.riven_estimate import build_estimate
from ..service.smart_match import remember_candidates, resolve_selection
from .common import command_tool, page_result, result


def _query(event: AstrMessageEvent, raw: str, command: str) -> str:
    return resolve_selection(event.unified_msg_origin, raw, command) or raw.strip()


def _candidates(event: AstrMessageEvent, names: list[str], command: str) -> str:
    if not names:
        return "未找到匹配项。"
    names = names[:15]
    remember_candidates(event.unified_msg_origin, names, command)
    return result({"候选": names, "提示": "使用完整名称或从 1 开始的候选序号重新查询。"})


def _remember(event: AstrMessageEvent, command: str, entries: list[WhisperEntry | None]) -> None:
    whisper_service.remember(event.unified_msg_origin, str(event.get_sender_id() or ""), command, entries)


@command_tool("wf_market_orders")
async def market_orders(self: object, event: AstrMessageEvent, query: str) -> str:
    """查询 Warframe.Market 物品价格和买卖订单（WM） / Player market orders.

    Args:
        query (str): 物品名称或候选序号，可加满级、购买或出售、PC/PS4/XBOX/SWITCH/MOBILE。
    """
    keyword, platform, buying, max_rank = _parse_params(_query(event, query, "WM"))
    if not keyword:
        return "请输入物品名称。"
    found = await MarketOrdersService.search_market_orders(keyword, platform, buying, max_rank)
    if found.possible_items:
        return _candidates(event, found.possible_items, "WM")
    if not found.result:
        return f"未找到物品：{keyword}"
    _remember(event, "WM", found.result.whispers)
    return format_orders_markdown(found.result)


@command_tool("wf_market_riven")
async def riven_auctions(self: object, event: AstrMessageEvent, query: str) -> str:
    """查询 Warframe.Market 紫卡拍卖价格、词条及卖家（WR） / Riven auctions.

    Args:
        query (str): 武器名称或候选序号，可加词条，如 Braton Prime 暴击率,暴击伤害 无。
    """
    keyword, positive, negative = _split_riven_args(_query(event, query, "WR"))
    if not keyword:
        return "请输入武器名称。"
    found = await MarketRivenService.search_market_riven(keyword, positive_stats=positive, negative_stats=negative)
    if isinstance(found, tuple):
        return _candidates(event, found[0], "WR")
    if found is None:
        return f"未找到紫卡拍卖：{keyword}"
    _remember(event, "WR", found.whispers)
    return result(found)


async def _adversary(event: AstrMessageEvent, query: str, kind: str, command: str) -> str:
    keyword = _query(event, query, command)
    if not keyword:
        return "请输入武器名称。"
    found = await MarketService.search_market_lich_sister(keyword, kind)
    if not found:
        return f"未找到匹配的武器：{keyword}"
    names, auctions = found
    if auctions is None:
        return _candidates(event, names if isinstance(names, list) else [], command)
    _remember(event, command, auctions.whispers)
    return result(auctions)


@command_tool("wf_market_liches")
async def kuva_liches(self: object, event: AstrMessageEvent, query: str) -> str:
    """查询 Warframe 赤毒巫妖武器拍卖（CD） / Kuva Lich auctions.

    Args:
        query (str): 武器名称或候选序号。
    """
    return await _adversary(event, query, "lich", "CD")


@command_tool("wf_market_sisters")
async def sisters(self: object, event: AstrMessageEvent, query: str) -> str:
    """查询 Warframe 信条姐妹武器拍卖（XT） / Sister of Parvos auctions.

    Args:
        query (str): 武器名称或候选序号。
    """
    return await _adversary(event, query, "sister", "XT")


@command_tool("wf_whisper")
async def whisper(self: object, event: AstrMessageEvent, index: int) -> str:
    """获取当前发起人最近市场结果的游戏内私聊语句（w） / Retrieve a trade whisper.

    Args:
        index (int): 当前发起人上次价格查询中的私聊序号，从 1 开始。
    """
    if isinstance(index, float) and index.is_integer():
        index = int(index)
    if type(index) is not int or index < 1:
        return "私聊序号必须是从 1 开始的整数。"
    return whisper_service.reply_for(event.unified_msg_origin, str(event.get_sender_id() or ""), str(index))


@command_tool("wf_market_god_dump")
async def gold_ducats(self: object, event: AstrMessageEvent) -> str:
    """查询 Warframe 金垃圾（100 杜卡德）的日榜和小时榜 / Gold ducat rankings."""
    day, hour = await MarketDucatsService.get_gold_dump()
    return result({"日榜": day, "小时榜": hour})


@command_tool("wf_market_silver_dump")
async def silver_ducats(self: object, event: AstrMessageEvent) -> str:
    """查询 Warframe 银垃圾（45 至 99 杜卡德）的日榜和小时榜 / Silver ducat rankings."""
    day, hour = await MarketDucatsService.get_silver_dump()
    return result({"日榜": day, "小时榜": hour})


@command_tool("wf_relics")
async def relics(self: object, event: AstrMessageEvent, query: str, page: int = 1) -> str:
    """按遗物名或掉落物查询 Warframe 遗物、奖励及稀有度 / Relic rewards.

    Args:
        query (str): 遗物名称（如中纪 A1）或奖励名称（如 Frost Prime）。
        page (int): 页码，从 1 开始。
    """
    if not query.strip() or _tier_only(query):
        return "请提供遗物编号（如中纪 A1）或奖励名称。"
    found = await RelicsService.find_by_name_or_reward(query.strip())
    rows = [{"遗物": r.name, "奖励": [{"名称": item.get_reward_name(), "稀有度": item.rarity}
                                    for item in r.relic_rewards]} for r in found]
    return page_result(rows, page)


def _read_image(encoded: str) -> Image.Image:
    with Image.open(BytesIO(b64decode(encoded))) as image:
        return image.convert("RGB")


@command_tool("wf_riven_analyse")
async def analyse_riven(self: object, event: AstrMessageEvent) -> str:
    """识别用户本条消息内的一张 Warframe 紫卡截图并分析词条 / Analyse an attached Riven screenshot."""
    images = [c for c in event.message_obj.message if isinstance(c, Comp.Image)]
    if len(images) != 1:
        return "请在同一条消息中附上一张紫卡截图。"
    encoded = await images[0].convert_to_base64()
    with await asyncio.to_thread(_read_image, encoded) as image:
        outcome = await RivenAnalyseService.analyse_image(image)
    return result({
        "status": outcome.status, "query": outcome.query,
        "results": [{"分析": row, "加成估算": build_estimate(row.profile, row.attributes) if row.profile else None}
                    for row in outcome.results],
    })


@command_tool("wf_riven_market")
async def riven_market(self: object, event: AstrMessageEvent) -> str:
    """查询独立 Riven Market（RM）支持状态 / Standalone Riven Market availability."""
    return "RM 指令暂未实现。查询 Warframe.Market 紫卡拍卖请使用 llm_nyxbot_get_riven_auctions。"
