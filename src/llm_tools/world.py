"""公开世界状态指令的文本查询 / Text tools for public WorldState commands."""
from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable
from functools import partial
from typing import Any

from astrbot.api.event import AstrMessageEvent

from ...registry import command_prefix
from ..help.catalog import build_help_sections
from ..help.dispatch import COMMAND_HANDLERS
from ..render.card_alert import render_alert_card
from ..render.card_arbitration import render_arbitration_card, render_arbitration_list_card
from ..render.card_calendar_seasons import render_calendar_seasons_card
from ..render.card_conquest import render_conquest_card
from ..render.card_daily_deals import render_daily_deals_card
from ..render.card_descent import render_descent_card
from ..render.card_fissures import render_fissure_card
from ..render.card_invasions import draw_invasion_card
from ..render.card_lite_sortie import render_lite_sortie_card
from ..render.card_prime_vault_trader import render_prime_vault_trader_card
from ..render.card_renderer import CardRenderer
from ..render.card_season_info import render_season_info_card
from ..render.card_sortie import render_sortie_card
from ..render.card_syndicate import render_syndicate_card
from ..render.card_void_trader import render_void_trader_card
from ..render.card_weekly_vault_bonus import render_weekly_vault_bonus_card
from ..service.arbitration import ArbitrationService
from ..service.world_state import WorldStateService as WS
from ..util.query_diagnostics import report_query_issue
from ..wenum.fissure_type import FissureTypeEnum
from ..wenum.world_state.syndicate import SyndicateEnum
from .common import command_tool, result


async def _send_card(event: AstrMessageEvent, render_func: Any, data: object, description: str) -> str:
    """渲染卡片图片发给用户，返回简短确认给 LLM。"""
    if data is None or (isinstance(data, list) and not data):
        return f"暂无{description}数据。"
    chain = await CardRenderer.render_card_to_chain_result(render_func, data)
    await event.send(event.chain_result(chain))
    count = len(data) if isinstance(data, list) else 1
    return f"已将{description}卡片图片发送给用户（共 {count} 条），详情以图片为准。"


def _register_card_query(
    name: str,
    command: str,
    description: str,
    fetch: Callable[[], Awaitable[object]],
    render_func: Any,
    *,
    pick: Callable | None = None,
) -> None:
    """每条卡片查询生成一个独立 LLM 工具，渲染图片后以简短确认告知模型。"""
    async def query(self: object, event: AstrMessageEvent) -> str:
        data = await fetch()
        if pick is not None:
            if not data:
                return f"暂无{description}数据。"
            data = pick(data)
        return await _send_card(event, render_func, data, description)

    query.__name__ = name
    query.__doc__ = f"Warframe {description}（以卡片图片形式发送给用户，工具返回发送确认）"
    command_tool(COMMAND_HANDLERS[command][1])(query)


_CARD_QUERIES = (
    # (工具名, 指令名, 描述, 数据获取, 渲染函数, 列表取首)
    ("alerts", "警报", "警报任务与奖励", WS.get_alerts, render_alert_card, None),
    ("sorties", "突击", "每日突击的任务、阵营与限制", WS.get_sorties, render_sortie_card, lambda x: x[0]),
    ("archon_hunt", "执刑官猎杀", "本周执刑官猎杀", WS.get_lite_sortie, render_lite_sortie_card, lambda x: x[0]),
    ("fissures", "裂隙", "普通虚空裂隙",
     partial(WS.get_fissures, FissureTypeEnum.ACTIVE_MISSION), render_fissure_card, None),
    ("steel_fissures", "钢铁裂隙", "钢铁裂隙",
     partial(WS.get_fissures, FissureTypeEnum.STEEL_PATH), render_fissure_card, None),
    ("void_storms", "九重天裂隙", "九重天裂隙",
     partial(WS.get_fissures, FissureTypeEnum.VOID_STORMS), render_fissure_card, None),
    ("invasions", "入侵", "当前入侵的节点与双方奖励", WS.get_invasions, draw_invasion_card, None),
    ("daily_deals", "每日特惠", "达尔沃每日特惠", WS.get_daily_deals, render_daily_deals_card, None),
    ("nightwave", "电波", "午夜电波挑战与声望", WS.get_season_info, render_season_info_card, None),
    ("conquests", "科研", "深层和时光科研的任务、变量和风险", WS.get_conquests, render_conquest_card, None),
)

for _name, _command, _description, _fetch, _render, _pick in _CARD_QUERIES:
    _register_card_query(_name, _command, _description, _fetch, _render, pick=_pick)


async def _send_bounty_card(event: AstrMessageEvent, syndicate: SyndicateEnum, name: str) -> str:
    """赏金工具公共路径：拿原始 SyndicateMission 渲染发图。"""
    mission = await WS.get_syndicate_mission(syndicate)
    if mission is None:
        return f"暂无{name}赏金数据。"
    chain = await CardRenderer.render_card_to_chain_result(render_syndicate_card, mission)
    await event.send(event.chain_result(chain))
    return f"已将{name}赏金卡片图片发送给用户，详情以图片为准。"


@command_tool("wf_syndicate_cetus")
async def cetus_bounties(self: object, event: AstrMessageEvent) -> str:
    """查询 Warframe 希图斯（Cetus）赏金任务，以卡片图片形式发送给用户。"""
    return await _send_bounty_card(event, SyndicateEnum.CetusSyndicate, "希图斯")


@command_tool("wf_syndicate_entrati")
async def entrati_bounties(self: object, event: AstrMessageEvent) -> str:
    """查询 Warframe 英择谛（Entrati）赏金任务，以卡片图片形式发送给用户。"""
    return await _send_bounty_card(event, SyndicateEnum.EntratiSyndicate, "英择谛")


@command_tool("wf_syndicate_solaris")
async def solaris_bounties(self: object, event: AstrMessageEvent) -> str:
    """查询 Warframe 索拉里斯（Solaris United）赏金任务，以卡片图片形式发送给用户。"""
    return await _send_bounty_card(event, SyndicateEnum.SolarisSyndicate, "索拉里斯")


@command_tool("wf_arbitration")
async def arbitration(self: object, event: AstrMessageEvent) -> str:
    """查询 Warframe 当前仲裁，以卡片图片形式发送给用户。"""
    entry = await ArbitrationService.get_arbitration()
    if entry is None:
        return "暂无当前仲裁数据。"
    views = await ArbitrationService.to_views([entry])
    chain = await CardRenderer.render_card_to_chain_result(render_arbitration_card, views[0])
    await event.send(event.chain_result(chain))
    return "已将当前仲裁卡片图片发送给用户，详情以图片为准。"


@command_tool("wf_arbitration_table")
async def arbitration_schedule(self: object, event: AstrMessageEvent) -> str:
    """查询 Warframe 推荐的未来仲裁与评级（S/A/B），以卡片图片形式发送给用户。"""
    views = await ArbitrationService.to_views(await ArbitrationService.get_arbitration_list())
    if not views:
        return "暂无仲裁排期数据。"
    chain = await CardRenderer.render_card_to_chain_result(render_arbitration_list_card, views)
    await event.send(event.chain_result(chain))
    return f"已将仲裁排期卡片图片发送给用户（共 {len(views)} 条），详情以图片为准。"


@command_tool("wf_weekly_vault_bonus")
async def clan_vault(self: object, event: AstrMessageEvent) -> str:
    """查询 Warframe 氏族金库加成地区与分档奖励，以卡片图片形式发送给用户。"""
    entries = await WS.get_weekly_vault_bonus_rewards()
    if not entries:
        return "暂无氏族金库数据。"
    for entry in entries:
        chain = await CardRenderer.render_card_to_chain_result(render_weekly_vault_bonus_card, entry)
        await event.send(event.chain_result(chain))
    return f"已将氏族金库卡片图片发送给用户（共 {len(entries)} 张），详情以图片为准。"


@command_tool("wf_void_trader")
async def void_trader(self: object, event: AstrMessageEvent) -> str:
    """查询 Warframe 虚空商人（奸商）的位置、排期与商品，以卡片图片形式发送给用户。"""
    trader = await WS.get_void_trader()
    if not trader:
        return "暂无虚空商人数据。"
    chain = await CardRenderer.render_card_to_chain_result(render_void_trader_card, trader)
    await event.send(event.chain_result(chain))
    return "已将虚空商人卡片图片发送给用户，详情以图片为准。"


@command_tool("wf_prime_vault_trader")
async def varzia(self: object, event: AstrMessageEvent) -> str:
    """查询 Warframe 火星集市瓦奇娅的限定和常驻商品，以卡片图片形式发送给用户。"""
    trader = await WS.get_prime_vault_trader()
    if not trader:
        return "暂无火星集市数据。"
    chain = await CardRenderer.render_card_to_chain_result(render_prime_vault_trader_card, trader)
    await event.send(event.chain_result(chain))
    return "已将火星集市卡片图片发送给用户，详情以图片为准。"


@command_tool("wf_calendar_1999")
async def calendar(self: object, event: AstrMessageEvent) -> str:
    """查询 Warframe 1999 日历的月、日、挑战和奖励，以卡片图片形式发送给用户。"""
    seasons = await WS.get_known_calendar_seasons()
    if not seasons:
        return "暂无 1999 日历数据。"
    chain = await CardRenderer.render_card_to_chain_result(render_calendar_seasons_card, seasons)
    await event.send(event.chain_result(chain))
    return "已将 1999 日历卡片图片发送给用户，详情以图片为准。"


@command_tool("wf_descent")
async def descendia(self: object, event: AstrMessageEvent) -> str:
    """查询 Warframe 沉沦之地排期、楼层奖励和奖池，以卡片图片形式发送给用户。"""
    descent = await WS.get_descent()
    chain = await CardRenderer.render_card_to_chain_result(render_descent_card, descent)
    await event.send(event.chain_result(chain))
    return "已将沉沦之地卡片图片发送给用户，详情以图片为准。"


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


@command_tool("wf_help")
async def help_commands(self: object, event: AstrMessageEvent) -> str:
    """列出 Warframe 助手的玩家指令、用途和参数 / Player command help."""
    return result([{"用法": entry.usage, "说明": entry.description, "参数": entry.arg_hint}
                   for section in build_help_sections(command_prefix) for entry in section.entries
                   if entry.command not in {"更新仲裁", "更新分级"}])
