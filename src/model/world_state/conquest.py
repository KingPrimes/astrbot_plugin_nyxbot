"""
Conquest Model / 科研模型（深层科研 + 时光科研）

API 字段名直译是"征服"，真实数据核对下来对应的其实是游戏里"科研"
（Archimedea）这一整类机制，一次 WorldState 响应里通常同时带
两条记录，用 type 字段区分：
- Type == "CT_LAB"：深层科研（Deep Archimedea）。灰机wiki 原文
  "深层科研致力于将低语者赶出阿尔布雷希特的实验室"——LAB 对应
  "实验室"；真实数据里这类记录的 faction 全是 FC_MITW（墙中人/
  低语者），由"科维兽"集团声望达到 5 级解锁。
- Type == "CT_HEX"：时光科研（Temporal Archimedea）。致力于解决
  霍瓦尼亚（Höllvania）内的敌对势力，在卡娅处解锁；真实数据里这
  类记录的 faction 是 FC_TECHROT/FC_SCALDRA，均为 1999/Höllvania
  新增敌人，HEX 对应"The Hex"剧情阵营。
两者均为"三个连续任务、中途不许换装、难度递增"的组合任务：
Missions 数组固定 3 个元素，difficulties[].type 含 CD_NORMAL/
CD_HARD 两档。missionType 出现过 MT_ALCHEMY（Alchemy）；
difficulties[].deviation 出现过 "HighScalingLegacyte"（对应
Legacyte Harvest 机制，深层科研的 1999 变体任务之一）。
不要和 Descent（沉沦之地/The Descendia）搞混——历史注释曾把
"Deep Archimedea"错贴在 Descent 身上，这里才是真正与科研
（Archimedea）家族相关的字段。
继承 BastWorldState，包含 Type、Missions、Variables、RandomSeed。
"""
from __future__ import annotations

from pydantic import Field

from .base import BastWorldState


class Conquest(BastWorldState):
    """科研 / Archimedea（API 字段名: Conquest，含深层科研 Deep
    Archimedea 与时光科研 Temporal Archimedea，用 type 字段区分）

    对应游戏机制: Archimedea extends BastWorldState
    """

    type: str | None = Field(default=None, alias="Type")
    missions: list[dict] = Field(default_factory=list, alias="Missions")
    variables: list[str] = Field(default_factory=list, alias="Variables")
    random_seed: int | None = Field(default=None, alias="RandomSeed")
