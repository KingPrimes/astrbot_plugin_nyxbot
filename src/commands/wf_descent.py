"""wf_descent - /沉沦之地 - 查看沉沦之地（The Descendia）奖励一览"""
from __future__ import annotations

from astrbot.api.event import AstrMessageEvent

from ...registry import wf
from ..render.card_descent import render_descent_card
from ..render.card_renderer import CardRenderer
from ..service.world_state import WorldStateService


@wf.command("沉沦之地", alias=["炼狱", "地狱塔"])
async def wf_descent(self, event: AstrMessageEvent):
    """查看沉沦之地（The Descendia）奖励一览"""

    descent = await WorldStateService.get_descent()

    result = await CardRenderer.render_card_to_chain_result(
        render_descent_card, descent
    )
    yield event.chain_result(result)
