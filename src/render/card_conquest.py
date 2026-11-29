"""科研（深层科研 / 时光科研）卡片渲染器。

真实数据里 Conquest.missions/difficulties 都是原始 dict（游戏内部专属
枚举代码），没有整体强类型化。faction/missionType 复用项目已有的
FactionEnum/MissionTypeEnum（已覆盖 FC_MITW=墙中人、FC_TECHROT=科腐者、
FC_SCALDRA=炽蛇军、MT_ALCHEMY=元素转换 等），未命中的值安全回退原始代码；
difficulties[].deviation/risks、顶层 Variables 没有可靠的完整中文译名
来源，用 split_camel_case 做驼峰转空格展示，不强行翻译。

版式：每条 Conquest（深层/时光，0~2 条）各占一个区块——小标题 + 剩余时间
+ 整体变量 + 3 个任务（任务类型/阵营 + 普通/钢铁两档 deviation+risks）。
"""
from __future__ import annotations

from typing import TYPE_CHECKING, Any

from . import card_frame as frame
from . import components as C
from .card_size import CardSpec, CustomBlock, measure_card_size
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


def _format_tokens(values: list[str]) -> str:
    """多个驼峰代号格式化后用顿号连接；空列表返回"无"。"""
    if not values:
        return "无"
    return "、".join(split_camel_case(v) for v in values)


def _mission_lines(mission: dict[str, Any], index: int) -> list[str]:
    """把一个 Mission dict 格式化为若干行文本。"""
    faction = _safe_display(FactionEnum, mission.get("faction"))
    mission_type = _safe_display(MissionTypeEnum, mission.get("missionType"))
    lines = [f"任务{index}：{mission_type}（{faction}）"]
    for diff in mission.get("difficulties") or []:
        diff_name = _DIFFICULTY_NAMES.get(diff.get("type"), diff.get("type") or "未知")
        deviation = split_camel_case(diff.get("deviation") or "") or "无"
        risks = _format_tokens(diff.get("risks") or [])
        lines.append(f"　{diff_name}：{deviation}｜风险：{risks}")
    return lines


def _conquest_lines(conquest: Conquest) -> list[str]:
    """把一条 Conquest 格式化为完整的文本行列表。"""
    type_name = _TYPE_NAMES.get(conquest.type, conquest.type or "未知")
    time_left = conquest.time_left or "未知"
    lines = [f"【{type_name}】剩余 {time_left}"]
    lines.append(f"变量：{_format_tokens(list(conquest.variables))}")
    for i, mission in enumerate(conquest.missions, start=1):
        lines.extend(_mission_lines(mission, i))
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
