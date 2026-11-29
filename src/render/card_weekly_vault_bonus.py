"""氏族金库周常加成（Clan Weekly Initiatives）卡片渲染器 — 参照瓦奇娅火星集市版式。

版式：页头 + 信息条（加成星球 / 第几周）+ 奖励档位表格（门槛 / 数量 /
奖励 / 状态）+ 看板娘 + 署名。通常只有 1~2 条记录（本周/下周），
每条各画一张卡——多条时由调用方逐张渲染，这里只处理单条。
"""
from __future__ import annotations

from typing import TYPE_CHECKING

from . import card_frame as frame
from . import components as C
from .card_size import CardSpec, ChipsBlock, TableBlock, measure_card_size
from .design import SPACE
from .theme import current_theme

if TYPE_CHECKING:
    from PIL import Image

    from ..model.world_state import WeeklyVaultBonusRewards
    from .card_renderer import CardRenderer

_TITLE = "氏族金库周常加成"


def _item_name(raw: str | None) -> str:
    """路径式物品名取最后一段，下划线换空格（翻译没命中时的兜底展示）。"""
    text = raw or "未知奖励"
    if "/" in text:
        text = text.rsplit("/", 1)[-1]
    return text.replace("_", " ")


def render_weekly_vault_bonus_card(
    renderer: CardRenderer,
    entry: WeeklyVaultBonusRewards,
) -> Image.Image:
    """绘制氏族金库周常加成卡片。

    Args:
        renderer: CardRenderer 实例（保留参数以兼容渲染入口）。
        entry: WeeklyVaultBonusRewards 模型（单条，本周或下周）。
    """
    theme = current_theme()
    palette = theme.palette

    region = _item_name(entry.bonus_region) if entry.bonus_region else "未知星球"
    week = str(entry.week_count) if entry.week_count is not None else "未知"

    columns = [
        C.Column("门槛", 1.0, "left", 80),
        C.Column("数量", 1.0, "right", 90),
        C.Column("奖励", 3.0, "left", 200),
        C.Column("状态", 1.0, "center", 90),
    ]
    rows: list[list[tuple]] = []
    for reward in entry.rewards:
        threshold = str(reward.point_threshold) if reward.point_threshold is not None else "—"
        count = str(reward.item_count) if reward.item_count is not None else "—"
        reward_name = _item_name(reward.reward)
        status = "已认领" if reward.reward_claimed else "未认领"
        status_color = palette.text_dim if reward.reward_claimed else palette.gold
        rows.append(
            [
                (threshold, palette.text),
                (count, palette.text),
                (reward_name, palette.blue),
                (status, status_color),
            ]
        )
    chips = [("加成星球", region), ("周数", week)]
    if not rows:
        rows = [[("暂无奖励数据", palette.text_muted), ("—", palette.text_dim),
                  ("—", palette.text_dim), ("—", palette.text_dim)]]

    size = measure_card_size(
        CardSpec(
            title=_TITLE,
            blocks=[ChipsBlock(chips), TableBlock(columns=columns, rows=rows)],
            standing="md",
        )
    )

    page = C.new_page(theme, size.width, size.height)
    y = C.draw_header(page, _TITLE)
    y = C.draw_chips(page, chips, y) + SPACE["md"]
    y = C.draw_table(page, columns, rows, y)
    frame.draw_standing_block(page, y, "md")
    frame.draw_footer_block(page)
    return page.cb.to_image()
