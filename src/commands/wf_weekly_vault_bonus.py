"""wf_weekly_vault_bonus - /氏族金库 - 查看氏族金库周常加成奖励"""
from __future__ import annotations

from astrbot.api.event import AstrMessageEvent

from ...registry import wf
from ..render.card_renderer import CardRenderer
from ..render.card_weekly_vault_bonus import render_weekly_vault_bonus_card
from ..service.world_state import WorldStateService


@wf.command("氏族金库", alias=["金库周常", "氏族周常"])
async def wf_weekly_vault_bonus(self, event: AstrMessageEvent):
    """查看氏族金库周常加成奖励（Clan Weekly Initiatives）"""

    entries = await WorldStateService.get_weekly_vault_bonus_rewards()

    if not entries:
        yield event.plain_result("暂无氏族金库周常加成数据")
        return

    for entry in entries:
        result = await CardRenderer.render_card_to_chain_result(
            render_weekly_vault_bonus_card, entry
        )
        yield event.chain_result(result)
