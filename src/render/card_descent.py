"""沉沦之地（The Descendia）奖励对照表卡片渲染器。

这份奖励表是游戏内置的固定规则，不随 WorldState 每周轮换变化——
WorldState 的 ``Descents[].Challenges`` 字段只有 21 层的具体关卡配置
（Type/Level/Specs/Auras，游戏内部专属枚举代码，没有可靠的完整中文
译名来源），没有任何奖励字段，所以这里不解析 API 数据展示奖励，而是
维护一份静态对照表。数据来源：主人提供的游戏内奖励说明截图
（2026-11-29），逐字核对录入，不是翻译/推测。

版式：页头 + 信息条（剩余时间）+ 普通/钢铁之路两套键值块 + 奖池文本块
+ 底部说明 + 看板娘 + 署名。
"""
from __future__ import annotations

from typing import TYPE_CHECKING

from . import card_frame as frame
from . import components as C
from .card_size import CardSpec, ChipsBlock, KvBlock, TextBlock, measure_card_size
from .design import FONT, SPACE, font
from .theme import current_theme

if TYPE_CHECKING:
    from PIL import Image

    from ..model.world_state import Descent
    from .card_renderer import CardRenderer

_TITLE = "沉沦之地 · 奖励一览"

# ── 普通模式 ──────────────────────────────────────────────────────────

_NORMAL_ROWS: tuple[tuple[str, str], ...] = (
    ("2/4/9/11/16/18层", "现金 x3万、内融核心 x2500、荧尘 x50、热火核 x25、怒火核 x5"),
    ("6/13层", "赋能奖池随机 1 个（奖池见下）"),
    ("20层", "赋能奖池随机 3 个（奖池见下）"),
    ("21层", "Forma蓝图、主/次/近战武器赋能槽连接器、增幅器赋能槽连接器"),
)

_NORMAL_AURA_POOL: tuple[str, ...] = (
    "加速赋能", "灵敏赋能", "蜘蛛赋能", "复仇者赋能", "觉醒赋能",
    "结果赋能", "偏折赋能", "爆发赋能", "狂怒赋能", "复原赋能",
    "冰冷赋能", "动量赋能", "消磁赋能", "幻象赋能", "精确赋能",
    "生机赋能", "愤怒赋能", "抗毒赋能", "速攻赋能", "节奏赋能",
    "诡计赋能", "通牒赋能", "迅速赋能", "胜利赋能", "温暖赋能",
)

# ── 钢铁之路 ──────────────────────────────────────────────────────────

_STEEL_ROWS: tuple[tuple[str, str], ...] = (
    ("2/9/16层", "热火核 x75、怒火核 x15"),
    (
        "4/11层",
        "Forma蓝图、近战/手枪/步枪/霰弹枪/Zaw/组合枪裂罅MOD、四件赋能槽连接器、"
        "3天经验值/资源数量/MOD掉落几率加成",
    ),
    ("6/13层", "MOD/赋能奖池随机 1 个（奖池见下）"),
    ("18层", "钢铁精华 x25"),
    ("20层", "MOD/赋能奖池随机 3 个（奖池见下）"),
    (
        "21层",
        "奥罗金催化剂/反应堆蓝图、全能Forma蓝图、夜灵晶体蓝图 x5、"
        "深红/蔚蓝/琥珀执刑官源力石",
    ),
)

_STEEL_AURA_POOL: tuple[str, ...] = (
    "主要堡垒", "主要衰弱", "主要过载", "专注赋能", "精湛赋能",
    "坚韧赋能", "规避赋能", "次要照射", "近战疾驰",
)

_NOTES: tuple[str, ...] = (
    "第21层炼狱必定掉落 Uriel 或 制胜者 的蓝图，不受每周获取上限影响",
    "每次击败罗瑟后会收到动态即时通讯消息（回放记录），共 21 条，每天最多 7 条",
)

_POOL_COLUMNS = 5


def descent_rewards() -> dict[str, object]:
    """提供与卡片相同的奖励说明 / Share the card's reward tables with text consumers."""
    return {
        "普通": dict(_NORMAL_ROWS), "普通赋能奖池": _NORMAL_AURA_POOL,
        "钢铁之路": dict(_STEEL_ROWS), "钢铁奖池": _STEEL_AURA_POOL, "说明": _NOTES,
    }


def _chunk_pool(pool: tuple[str, ...], columns: int = _POOL_COLUMNS) -> list[str]:
    """把奖池名字按固定列数拼接成若干行文本（顿号分隔）。"""
    return [
        "、".join(pool[i : i + columns])
        for i in range(0, len(pool), columns)
    ]


def _draw_left_lines(
    page: C.Page, lines: list[str], y: int, size: str = "base", muted: bool = True,
) -> int:
    """左对齐逐行绘制纯文本，返回绘制后的 y。

    Args:
        muted: True 用暗色（奖池/说明文字），False 用主文本色（小节标题）。
    """
    text_font = font(size)
    row_h = FONT[size] + SPACE["xs"]
    palette = page.palette
    color = palette.text_dim if muted else palette.text
    for line in lines:
        page.cb.set_color(color).set_font(text_font)
        page.cb.add_text(line, page.content_x, y)
        y += row_h
    return y


def _format_time_left(descent: Descent | None) -> str:
    if descent is None:
        return "暂无排期数据"
    return descent.time_left or "未知"


def render_descent_card(
    renderer: CardRenderer,
    descent: Descent | None,
) -> Image.Image:
    """绘制沉沦之地奖励对照表卡片。

    Args:
        renderer: CardRenderer 实例（保留参数以兼容渲染入口）。
        descent: 当前/下一轮 Descent 模型，仅用于显示剩余时间；
            为 None 时奖励表照常显示，只是剩余时间显示"暂无排期数据"。
    """
    theme = current_theme()

    chips = [("剩余", _format_time_left(descent))]
    normal_pool_lines = _chunk_pool(_NORMAL_AURA_POOL)
    steel_pool_lines = _chunk_pool(_STEEL_AURA_POOL)

    # blocks 的 gap 必须和下方绘制时实际累加的间距一一对应（先量后建页）
    blocks = [
        ChipsBlock(chips, gap=SPACE["lg"]),
        TextBlock(lines=["【普通】"], size="md", gap=SPACE["sm"]),
        KvBlock(_NORMAL_ROWS, gap=SPACE["sm"]),
        TextBlock(lines=normal_pool_lines, size="base", gap=SPACE["lg"]),
        TextBlock(lines=["【钢铁之路】"], size="md", gap=SPACE["sm"]),
        KvBlock(_STEEL_ROWS, gap=SPACE["sm"]),
        TextBlock(lines=steel_pool_lines, size="base", gap=SPACE["lg"]),
        TextBlock(lines=list(_NOTES), size="sm"),
    ]
    size = measure_card_size(
        CardSpec(title=_TITLE, blocks=blocks, standing="md", header_gap=SPACE["md"])
    )

    page = C.new_page(theme, size.width, size.height)
    y = C.draw_header(page, _TITLE) + SPACE["md"]
    y = C.draw_chips(page, chips, y) + SPACE["lg"]

    y = _draw_left_lines(page, ["【普通】"], y, size="md", muted=False) + SPACE["sm"]
    y = C.draw_kv(page, list(_NORMAL_ROWS), y) + SPACE["sm"]
    y = _draw_left_lines(page, normal_pool_lines, y) + SPACE["lg"]

    y = _draw_left_lines(page, ["【钢铁之路】"], y, size="md", muted=False) + SPACE["sm"]
    y = C.draw_kv(page, list(_STEEL_ROWS), y) + SPACE["sm"]
    y = _draw_left_lines(page, steel_pool_lines, y) + SPACE["lg"]

    y = _draw_left_lines(page, list(_NOTES), y, size="sm")

    frame.draw_standing_block(page, y, "md")
    frame.draw_footer_block(page)
    return page.cb.to_image()
