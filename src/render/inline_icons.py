"""伤害标签的行内图标绘制 / Inline rendering for Warframe damage tags."""
from __future__ import annotations

import re
from collections.abc import Iterator
from dataclasses import dataclass
from functools import lru_cache

from PIL import Image, ImageDraw, ImageFont

from .design import RGB
from .font_manager import FontManager
from .icon_draw import icon_tint
from .icon_registry import ICON_SIZE_MIN, ICONS, IconEntry
from .theme import current_theme

_Font = ImageFont.FreeTypeFont | ImageFont.ImageFont

# 游戏 ExportTextIcons 伤害标签对应现有字形 / Game ExportTextIcons tags and their registered glyphs.
_DAMAGE_KEYS = {
    "DT_IMPACT": "IMPACT",
    "DT_SLASH": "SLASH",
    "DT_PUNCTURE": "PUNCTURE",
    "DT_FIRE": "HEAT",
    "DT_FREEZE": "COLD",
    "DT_ELECTRICITY": "ELECTRICITY",
    "DT_POISON": "TOXIN",
    "DT_EXPLOSION": "BLAST",
    "DT_RADIATION": "RADIATION",
    "DT_GAS": "GAS",
    "DT_MAGNETIC": "MAGNETIC",
    "DT_VIRAL": "VIRAL",
    "DT_CORROSIVE": "CORROSIVE",
    "DT_RADIANT": "VOID",
}
_ICONS_BY_TAG = {
    f"<{tag}{suffix}>": ICONS.require(key)
    for tag, key in _DAMAGE_KEYS.items()
    for suffix in ("", "_COLOR", "_COLOR_NO_ADV")
}
_DAMAGE_TAG_RE = re.compile("(" + "|".join(re.escape(tag) for tag in _ICONS_BY_TAG) + ")")
_TEXT_TAG_RE = re.compile(r"<[^<>\s]+>")


@dataclass(frozen=True, slots=True)
class _TextRun:
    """共用的绘制位置 / Shared drawing position for one text or icon run."""

    text: str
    x: int
    y: int
    icon: IconEntry | None = None
    size: int = 0


def iter_text_units(text: str) -> Iterator[str]:
    """按字符迭代，保留完整标签 / Iterate characters with each tag kept intact."""
    start = 0
    for match in _TEXT_TAG_RE.finditer(text):
        yield from text[start:match.start()]
        yield match[0]
        start = match.end()
    yield from text[start:]


def _layout(draw: ImageDraw.ImageDraw, text: str, font: _Font | None) -> Iterator[_TextRun]:
    """按正文墨迹高排版 / Size icons against the ink height of body text."""
    _, top, _, bottom = draw.textbbox((0, 0), "Ay", font=font)
    size = max(1, bottom - top)
    # 沿用 Pillow 的默认多行间距 / Use Pillow's default multiline spacing.
    line_step = draw.textbbox((0, 0), "A", font=font)[3] + 4
    for index, line in enumerate(text.split("\n")):
        advance = 0.0
        y = index * line_step
        for part in _DAMAGE_TAG_RE.split(line):
            if not part:
                continue
            if icon := _ICONS_BY_TAG.get(part):
                yield _TextRun(part, round(advance), y + top, icon, size)
                advance += size
            else:
                yield _TextRun(part, round(advance), y)
                advance += draw.textlength(part, font=font)


def get_text_bbox(draw: ImageDraw.ImageDraw, text: str, font: _Font | None = None) -> tuple[int, int, int, int]:
    """测量普通文本或文字与图标的组合 / Measure plain text or a mix of text and icons."""
    if _DAMAGE_TAG_RE.search(text) is None:
        return draw.textbbox((0, 0), text, font=font)

    boxes = [
        (run.x, run.y, run.x + run.size, run.y + run.size)
        if run.icon is not None else draw.textbbox((run.x, run.y), run.text, font=font)
        for run in _layout(draw, text, font)
    ]
    left, top, right, bottom = zip(*boxes, strict=True)
    return min(left), min(top), max(right), max(bottom)


@lru_cache(maxsize=128)
def _icon_mask(char: str, size: int) -> Image.Image:
    """按最小图标字号渲染后缩入正文 / Rasterize at the icon font minimum before fitting the text."""
    source_size = max(size, ICON_SIZE_MIN)
    mask = Image.new("L", (source_size, source_size))
    ImageDraw.Draw(mask).text((0, 0), char, fill=255, font=FontManager.get_wf_icon_font(source_size))
    return mask if size == source_size else mask.resize((size, size), Image.Resampling.LANCZOS)


def draw_text(
    draw: ImageDraw.ImageDraw,
    text: str,
    x: int,
    y: int,
    *,
    fill: RGB,
    font: _Font | None = None,
    color_icons: bool = True,
) -> None:
    """按原顺序绘制正文和已登记的伤害标签 / Draw text and registered damage tags in order."""
    if _DAMAGE_TAG_RE.search(text) is None:
        draw.text((x, y), text, fill=fill, font=font)
        return

    for run in _layout(draw, text, font):
        pos = (x + run.x, y + run.y)
        if run.icon is None:
            draw.text(pos, run.text, fill=fill, font=font)
        else:
            color = icon_tint(run.icon, current_theme()) if color_icons else fill
            draw.bitmap(pos, _icon_mask(run.icon.char, run.size), fill=color)
