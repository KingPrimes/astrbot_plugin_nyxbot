"""wf_conquest - /科研 - 查看科研（深层科研 + 时光科研）"""
from __future__ import annotations

from astrbot.api.event import AstrMessageEvent

from ...registry import wf
from ..render.card_conquest import render_conquest_card
from ..render.card_renderer import CardRenderer
from ..service.world_state import WorldStateService


@wf.command("科研", alias=["深层科研", "时光科研"])
async def wf_conquest(self, event: AstrMessageEvent):
    """查看科研（深层科研 + 时光科研）"""

    conquests = await WorldStateService.get_conquests()

    result = await CardRenderer.render_card_to_chain_result(
        render_conquest_card, conquests
    )
    yield event.chain_result(result)
