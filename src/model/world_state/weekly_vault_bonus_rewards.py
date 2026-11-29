"""
WeeklyVaultBonusRewards Model / 氏族金库周常加成奖励模型

对应 API 字段: WeeklyVaultBonusRewards
对应游戏机制: Clan Weekly Initiatives（氏族周常倡议 / Clan Vault）——
每周随机选定一个星球作为加成区域（BonusRegion），氏族成员通过任务向
Clan Vault 捐献资源，累计进度达到四档门槛（PointThreshold）解锁对应奖励。
不继承 BastWorldState：原始 JSON 无 _id/Activation/Expiry 字段，该活动无到期时间，
只有递增的 WeekCount（每周一 00:00 UTC 重置）。
"""
from __future__ import annotations

from pydantic import Field

from .base import BaseModelWithAlias


class WeeklyVaultBonusRewards(BaseModelWithAlias):
    """氏族金库周常加成奖励 / Clan Weekly Initiatives Vault Bonus Rewards"""

    class RewardEntry(BaseModelWithAlias):
        """积分门槛奖励条目 / Point-threshold reward entry"""

        reward_claimed: bool | None = Field(default=None, alias="RewardClaimed")
        point_threshold: int | None = Field(default=None, alias="PointThreshold")
        item_count: int | None = Field(default=None, alias="ItemCount")
        reward: str | None = Field(default=None, alias="Reward")

    week_count: int | None = Field(default=None, alias="WeekCount")
    bonus_region: str | None = Field(default=None, alias="BonusRegion")
    rewards: list[RewardEntry] = Field(default_factory=list, alias="Rewards")
