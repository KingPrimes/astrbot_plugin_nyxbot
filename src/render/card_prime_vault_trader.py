"""瓦奇娅火星集市卡片渲染器 — 参照 card_void_trader.py 的版式。

版式：页头 + 信息条（位置 / 剩余时间 / 常驻商品数）+ 本期限定商品表格
（商品 / 瓦奇娅代币 / 星币）+ 看板娘 + 署名。常驻清单（evergreen_manifest）
数量较多（实测 80+ 件）且内容长期不变，不逐条展示，只在信息条提示数量。

商品清单可能很长：画布高度有上限，放不下的行主动截断并附提示行，
写法与虚空商人卡片一致（同一套 _fit_rows 逻辑）。
"""
from __future__ import annotations

from typing import TYPE_CHECKING

from . import card_frame as frame
from . import components as C
from .card_size import CardSpec, ChipsBlock, TableBlock, measure_card_size
from .design import SPACE
from .icon_registry import icon_char
from .theme import current_theme

if TYPE_CHECKING:
    from PIL import Image

    from ..model.world_state import PrimeVaultTrader
    from .card_renderer import CardRenderer

_TITLE = "瓦奇娅火星集市"


def _fit_rows(
    rows: list[list[tuple]],
    columns: list[C.Column],
    chips: list[tuple[str, str]],
) -> list[list[tuple]]:
    """把表格行裁剪到画布高度上限内，被裁时附「还有 N 件未展示」提示行。"""
    from .card_size import DEFAULT_MAX_HEIGHT

    probe = measure_card_size(
        CardSpec(
            title=_TITLE,
            blocks=[ChipsBlock(chips), TableBlock(columns=columns, rows=[])],
            standing="md",
        )
    )
    row_h = C.table_height(1) - C.table_height(0)
    max_rows = max(1, (DEFAULT_MAX_HEIGHT - probe.height) // row_h)
    if len(rows) <= max_rows:
        return rows

    hidden = len(rows) - (max_rows - 1)
    muted = current_theme().palette.text_dim
    hint_row = [
        (f"… 还有 {hidden} 件未展示", muted),
        ("", muted),
        ("", muted),
    ]
    return rows[: max_rows - 1] + [hint_row]


def _item_name(raw: str | None) -> str:
    """路径式物品名取最后一段，下划线换空格（翻译没命中时的兜底展示）。"""
    text = raw or "未知物品"
    if "/" in text:
        text = text.rsplit("/", 1)[-1]
    return text.replace("_", " ")


def _credits_text(value: int) -> str:
    return f"{value / 1000:.0f}K" if value >= 1000 else str(value)


def render_prime_vault_trader_card(
    renderer: CardRenderer,
    trader: PrimeVaultTrader,
) -> Image.Image:
    """绘制瓦奇娅火星集市卡片。

    Args:
        renderer: CardRenderer 实例（保留参数以兼容渲染入口）。
        trader: PrimeVaultTrader 模型。
    """
    theme = current_theme()
    palette = theme.palette

    location = trader.node or "未知位置"
    time_left = trader.time_left or "未知"
    evergreen_count = len(trader.evergreen_manifest)

    columns = [
        C.Column("商品", 3.4, "left", 220),
        C.Column("瓦奇娅代币", 1.5, "right", 120),
        C.Column("星币", 1.3, "right", 110),
    ]
    rows: list[list[tuple]] = []
    for item in trader.manifest:
        rows.append(
            [
                (_item_name(item.item_type), palette.blue),
                (
                    str(item.prime_price or 0),
                    palette.icon_ducats,
                    icon_char("ducats"),
                    palette.icon_ducats,
                ),
                (
                    _credits_text(item.regular_price or 0),
                    palette.icon_credits,
                    icon_char("credits"),
                    palette.icon_credits,
                ),
            ]
        )
    chips = [("位置", location), ("剩余", time_left), ("常驻商品", f"{evergreen_count} 件")]
    if not rows:
        rows = [[("本期暂无限定商品", palette.text_muted), ("—", palette.text_dim), ("—", palette.text_dim)]]
    else:
        rows = _fit_rows(rows, columns, chips)
    size = measure_card_size(
        CardSpec(
            title=_TITLE,
            blocks=[
                ChipsBlock(chips),
                TableBlock(columns=columns, rows=rows),
            ],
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
