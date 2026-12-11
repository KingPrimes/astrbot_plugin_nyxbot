"""科研（深层科研 / 时光科研）卡片渲染器。

阵营和任务类型复用项目枚举，变量、偏差和风险按游戏简中词条展示。
Faction and mission types use the shared enums. Variables, deviations and risks use game labels.

版式：每条 Conquest（深层/时光，0~2 条）各占一个区块——小标题 + 剩余时间
+ 整体变量 + 3 个任务（任务类型/阵营 + 普通/钢铁两档 deviation+risks）。
"""
from __future__ import annotations

from typing import TYPE_CHECKING, Any

from . import card_frame as frame
from . import components as C
from .card_size import CardSpec, CustomBlock, measure_card_size
from .conquest_labels import DEVIATION_NAMES, RISK_NAMES, VARIABLE_NAMES
from .design import FONT, SPACE, font
from .theme import current_theme
from ..util.string_utils import split_camel_case
from ..wenum.faction import FactionEnum
from ..wenum.mission_type import MissionTypeEnum

if TYPE_CHECKING:
    from PIL import Image

    from ..model.world_state import Conquest
    from .card_renderer import CardRenderer

_TITLE = "科研"

_TYPE_NAMES = {"CT_LAB": "深层科研", "CT_HEX": "时光科研"}
_DIFFICULTY_NAMES = {"CD_NORMAL": "普通", "CD_HARD": "钢铁"}


def _safe_display(enum_cls: type, code: str | None) -> str:
    """安全解析枚举显示名；未命中（游戏内部新代码）回退原始值。"""
    if not code:
        return "未知"
    try:
        return enum_cls(code).display_name
    except ValueError:
        return code


def _format_tokens(values: list[str], names: dict[str, str]) -> str:
    """翻译并连接多个代号 / Localize codes and join them for display."""
    if not values:
        return "无"
    return "、".join(names.get(value) or split_camel_case(value) for value in values)


def _mission_lines(mission: dict[str, Any], index: int, deviation_names: dict[str, str]) -> list[str]:
    """格式化任务和难度词条 / Format the mission and its difficulty modifiers."""
    faction = _safe_display(FactionEnum, mission.get("faction"))
    mission_type = _safe_display(MissionTypeEnum, mission.get("missionType"))
    lines = [f"任务{index}：{mission_type}（{faction}）"]
    for diff in mission.get("difficulties") or []:
        diff_name = _DIFFICULTY_NAMES.get(diff.get("type"), diff.get("type") or "未知")
        deviation_code = diff.get("deviation") or ""
        deviation = deviation_names.get(deviation_code) or split_camel_case(deviation_code) or "无"
        risks = _format_tokens(diff.get("risks") or [], RISK_NAMES)
        lines.append(f"　{diff_name}：{deviation}｜风险：{risks}")
    return lines


def _conquest_lines(conquest: Conquest) -> list[str]:
    """把一条 Conquest 格式化为完整的文本行列表。"""
    type_name = _TYPE_NAMES.get(conquest.type, conquest.type or "未知")
    time_left = conquest.time_left or "未知"
    lines = [f"【{type_name}】剩余 {time_left}"]
    lines.append(f"变量：{_format_tokens(conquest.variables, VARIABLE_NAMES)}")
    deviation_names = DEVIATION_NAMES.get(conquest.type or "", {})
    for i, mission in enumerate(conquest.missions, start=1):
        lines.extend(_mission_lines(mission, i, deviation_names))
    return lines


def _draw_lines(page: C.Page, lines: list[str], y: int) -> int:
    """逐行左对齐绘制；标题行（【】开头）用主文本色加粗区分，其余用暗色。"""
    palette = page.palette
    title_font = font("md")
    body_font = font("base")
    for line in lines:
        is_title = line.startswith("【")
        cur_font = title_font if is_title else body_font
        color = palette.text if is_title else palette.text_dim
        page.cb.set_color(color).set_font(cur_font)
        page.cb.add_text(line, page.content_x, y)
        y += (FONT["md"] if is_title else FONT["base"]) + SPACE["xs"]
    return y


def _measure_lines(lines: list[str]) -> tuple[int, int]:
    """精确计算 _draw_lines 实际绘制这些行所需的 (宽度, 高度)。

    必须和 _draw_lines 的字号/间距逻辑逐行对应（先量后建页），
    否则声明高度与实际绘制不一致会导致卡片裁切。
    """
    title_font = font("md")
    body_font = font("base")
    width = 0
    height = 0
    for line in lines:
        is_title = line.startswith("【")
        cur_font = title_font if is_title else body_font
        width = max(width, C.measure(line, cur_font))
        height += (FONT["md"] if is_title else FONT["base"]) + SPACE["xs"]
    return width, height


def render_conquest_card(
    renderer: CardRenderer,
    conquests: list[Conquest],
) -> Image.Image:
    """绘制科研（深层科研 + 时光科研）卡片。

    Args:
        renderer: CardRenderer 实例（保留参数以兼容渲染入口）。
        conquests: Conquest 模型列表（通常 0~2 条）。
    """
    theme = current_theme()

    if not conquests:
        all_lines = ["暂无科研数据"]
    else:
        all_lines = []
        for conquest in conquests:
            all_lines.extend(_conquest_lines(conquest))
            all_lines.append("")  # 区块之间空一行

    content_w, content_h = _measure_lines(all_lines)
    blocks = [CustomBlock(width=content_w, height=content_h)]
    size = measure_card_size(
        CardSpec(title=_TITLE, blocks=blocks, standing="md", header_gap=SPACE["md"])
    )

    page = C.new_page(theme, size.width, size.height)
    y = C.draw_header(page, _TITLE) + SPACE["md"]
    y = _draw_lines(page, all_lines, y)

    frame.draw_standing_block(page, y, "md")
    frame.draw_footer_block(page)
    return page.cb.to_image()
