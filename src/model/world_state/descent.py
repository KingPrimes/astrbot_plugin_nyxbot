"""
Descent Model / 沉沦之地模型

对应游戏机制: The Descendia（沉沦之地）——每周重置的地狱塔（DevilTower）下降玩法，
21 层 Challenge（Index 1~21），第 7/14/21 层为可退出的检查点。
真实数据佐证：Challenges[].Level 路径均为 /Lotus/Levels/DevilTower/...，
Type 枚举以 DT_ 前缀命名（如 DT_EXCAVATION/DT_BOSS），与 Deep Archimedea
（深层科研）无关（深层科研是另一套机制：Cavia 声望解锁、三关不换装备、
Research Points 积分，不含 DevilTower 关卡），此前注释误标为 Deep
Archimedea，已更正。
继承 BastWorldState，包含 RandSeed、Challenges（嵌套复杂结构）。
"""
from __future__ import annotations

from pydantic import Field

from .base import BastWorldState


class Descent(BastWorldState):
    """沉沦之地 / The Descendia

    对应游戏机制: The Descendia extends BastWorldState
    """

    rand_seed: int | None = Field(default=None, alias="RandSeed")
    challenges: list[dict] = Field(default_factory=list, alias="Challenges")
