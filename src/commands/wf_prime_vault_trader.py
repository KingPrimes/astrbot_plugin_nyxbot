"""wf_prime_vault_trader - /火星集市 or /瓦奇娅 - 查看瓦奇娅火星集市"""
from __future__ import annotations

from astrbot.api.event import AstrMessageEvent

from ...registry import wf
from ..render.card_prime_vault_trader import render_prime_vault_trader_card
from ..render.card_renderer import CardRenderer
from ..service.world_state import WorldStateService


@wf.command("火星集市", alias=["瓦奇娅", "金色复兴"])
async def wf_prime_vault_trader(self, event: AstrMessageEvent):
    """查看瓦奇娅火星集市（Prime Vault Trader / Varzia）"""

    pvt = await WorldStateService.get_prime_vault_trader()

    if not pvt:
        yield event.plain_result("瓦奇娅火星集市未找到数据")
        return

    result = await CardRenderer.render_card_to_chain_result(
        render_prime_vault_trader_card, pvt
    )
    yield event.chain_result(result)
