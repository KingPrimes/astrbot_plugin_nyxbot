"""
WorldState Model / 世界状态顶层模型

对应 Java: WorldState.java
聚合所有 WorldState 子模型，约 40 个字段。
计算属性（周期模型）通过 @property 按需构造。
"""
from __future__ import annotations

import time

from pydantic import Field

from ...wenum.world_state import SyndicateEnum
from ..base import BaseModelWithAlias
from .active_mission import ActiveMission
from .alert import Alert
from .cambion_cycle import CambionCycle
from .cetus_cycle import CetusCycle
from .conquest import Conquest
from .construction_projects import ConstructionProjects
from .daily_deals import DailyDeals
from .descent import Descent
from .duvalier_cycle import DuvalierCycle
from .earth_cycle import EarthCycle
from .endless_xp_choices import EndlessXpChoices
from .endless_xp_schedule import EndlessXpSchedule
from .event import Event
from .experiment_recommended import ExperimentRecommended
from .featured_guilds import FeaturedGuilds
from .flash_sale import FlashSale
from .global_upgrade import GlobalUpgrade
from .goal import Goal
from .hub_events import HubEvents
from .in_game_market import InGameMarket
from .invasion import Invasion
from .known_calendar_seasons import KnownCalendarSeasons
from .library_info import LibraryInfo
from .lite_sortie import LiteSortie
from .node_override import NodeOverride
from .prime_access_availability import PrimeAccessAvailability
from .prime_vault_trader import PrimeVaultTrader
from .pvp_challenge_instance import PVPChallengeInstance
from .season_info import SeasonInfo
from .sortie import Sortie
from .steel_path_offering import SteelPathOffering
from .syndicate_mission import SyndicateMission
from .vallis_cycle import VallisCycle
from .void_storms import VoidStorms
from .void_trader import VoidTrader
from .weekly_vault_bonus_rewards import WeeklyVaultBonusRewards
from .zariman_cycle import ZarimanCycle


class WorldState(BaseModelWithAlias):
    """世界状态 / World State

    对应 Java: WorldState
    顶层聚合模型，包含所有子模型。
    周期属性为 @property 计算属性（按需构造，不参与 JSON 序列化）。
    """

    model_config = {"arbitrary_types_allowed": True}

    # === JSON 反序列化字段 / JSON-deserialized fields ===

    # 裂隙任务 / Void Fissures
    active_missions: list[ActiveMission] = Field(default_factory=list, alias="ActiveMissions")
    # 警报任务 / Alerts
    alerts: list[Alert] = Field(default_factory=list, alias="Alerts")
    # 版本标签 / Build Label
    build_label: str | None = Field(default=None, alias="BuildLabel")
    # 征服 / Conquests
    conquests: list[Conquest] = Field(default_factory=list, alias="Conquests")
    # 建设项目 / Construction Projects
    construction_projects: list[ConstructionProjects] = Field(default_factory=list, alias="ConstructionProjects")
    # 每日特惠 / Daily Deals
    daily_deals: list[DailyDeals] = Field(default_factory=list, alias="DailyDeals")
    # 沉沦之地 / Descents
    descents: list[Descent] = Field(default_factory=list, alias="Descents")
    # 双衍王境奖励 / Duviri Endless XP Choices
    endless_xp_choices: list[EndlessXpChoices] = Field(default_factory=list, alias="EndlessXpChoices")
    # 双衍王境奖励排期 / Duviri Endless XP Schedule
    endless_xp_schedule: list[EndlessXpSchedule] = Field(default_factory=list, alias="EndlessXpSchedule")
    # 新闻/活动 / Events
    events: list[Event] = Field(default_factory=list, alias="Events")
    # 实验推荐 / Experiment Recommended
    experiment_recommended: list[ExperimentRecommended] = Field(default_factory=list, alias="ExperimentRecommended")
    # 精选氏族 / Featured Guilds
    featured_guilds: list[FeaturedGuilds] = Field(default_factory=list, alias="FeaturedGuilds")
    # 限时促销 / Flash Sales（商城限时调价配置，非独立玩法，详见 flash_sale.py）
    flash_sales: list[FlashSale] = Field(default_factory=list, alias="FlashSales")
    # SKU 促销 / SKU Sales —— 推测为特定平台商店（主机/手游应用商店）SKU 级别的促销配置，
    # 没有查到对应 wiki 机制说明；当前真实响应里是空数组，暂未见过有数据的样本。
    sku_sales: list[dict[str, object]] = Field(default_factory=list, alias="SkuSales")
    # 强制登出版本号 / Force Logout Version
    force_logout_version: int | None = Field(default=None, alias="ForceLogoutVersion")
    # 全局升级 / Global Upgrades
    global_upgrades: list[GlobalUpgrade] = Field(default_factory=list, alias="GlobalUpgrades")
    # 活动目标 / Goals
    goals: list[Goal] = Field(default_factory=list, alias="Goals")
    # 枢纽事件 / Hub Events
    hub_events: list[HubEvents] = Field(default_factory=list, alias="HubEvents")
    # 游戏内商城 / In-Game Market
    in_game_market: InGameMarket | None = Field(default=None, alias="InGameMarket")
    # 入侵 / Invasions
    invasions: list[Invasion] = Field(default_factory=list, alias="Invasions")
    # 1999日历 / Known Calendar Seasons
    known_calendar_seasons: list[KnownCalendarSeasons] = Field(default_factory=list, alias="KnownCalendarSeasons")
    # 图书馆信息 / Library Info
    library_info: LibraryInfo | None = Field(default=None, alias="LibraryInfo")
    # 执刑官猎杀 / Lite Sorties (Archon Hunt)
    lite_sorties: list[LiteSortie] = Field(default_factory=list, alias="LiteSorties")
    # 手机版本 / Mobile Version —— Warframe Mobile（手游版）当前客户端版本号字符串，
    # 真实数据样本如 "5.3.8.0"，纯版本号，不是玩法机制。
    mobile_version: str | None = Field(default=None, alias="MobileVersion")
    # 节点覆盖 / Node Overrides
    node_overrides: list[NodeOverride] = Field(default_factory=list, alias="NodeOverrides")
    # 瓦奇娅火星集市 / Prime Vault Traders
    prime_vault_traders: list[PrimeVaultTrader] = Field(default_factory=list, alias="PrimeVaultTraders")
    # Prime Access 可用性 / Prime Access Availability
    prime_access_availability: PrimeAccessAvailability | None = Field(default=None, alias="PrimeAccessAvailability")
    # Prime Vault 可用性列表 / Prime Vault Availabilities
    prime_vault_availabilities: list[bool] = Field(default_factory=list, alias="PrimeVaultAvailabilities")
    # Prime Token 可用性 / Prime Token Availability
    prime_token_availability: bool | None = Field(default=None, alias="PrimeTokenAvailability")
    # 项目百分比 / Project Percentage
    project_pct: list[float] = Field(default_factory=list, alias="ProjectPct")
    # 午夜电波 / Season Info (Nightwave)
    season_info: SeasonInfo | None = Field(default=None, alias="SeasonInfo")
    # 突击 / Sorties
    sorties: list[Sortie] = Field(default_factory=list, alias="Sorties")
    # 集团任务 / Syndicate Missions
    syndicate_missions: list[SyndicateMission] = Field(default_factory=list, alias="SyndicateMissions")
    # 服务器时间 / Server Time (milliseconds)
    time: int | None = Field(default=None, alias="Time")
    # 临时字段 / Tmp
    tmp: str | None = Field(default=None, alias="Tmp")
    # API 版本 / API Version
    version: int | None = Field(default=None, alias="Version")
    # 虚空风暴 / Void Storms (Railjack)
    void_storms: list[VoidStorms] = Field(default_factory=list, alias="VoidStorms")
    # 虚空商人 / Void Traders (Baro Ki'Teer)
    void_traders: list[VoidTrader] = Field(default_factory=list, alias="VoidTraders")
    # 世界种子 / World Seed
    world_seed: str | None = Field(default=None, alias="WorldSeed")
    # PVP 挑战实例 / PVP Challenge Instances
    pvp_challenge_instances: list[PVPChallengeInstance] = Field(default_factory=list, alias="PVPChallengeInstances")
    # PVP 替代模式 / PVP Alternative Modes
    pvp_alternative_modes: list[dict[str, object]] = Field(default_factory=list, alias="PVPAlternativeModes")
    # PVP 活跃锦标赛 / PVP Active Tournaments
    pvp_active_tournaments: list[dict[str, object]] = Field(default_factory=list, alias="PVPActiveTournaments")
    # Twitch 促销 / Twitch Promos
    twitch_promos: list[dict[str, object]] = Field(default_factory=list, alias="TwitchPromos")
    # 持续敌人 / Persistent Enemies
    persistent_enemies: list[dict[str, object]] = Field(default_factory=list, alias="PersistentEnemies")
    # 氏族金库周常加成奖励 / Clan Weekly Initiatives Vault Bonus Rewards
    weekly_vault_bonus_rewards: list[WeeklyVaultBonusRewards] = Field(
        default_factory=list, alias="WeeklyVaultBonusRewards"
    )

    # === 计算属性 / Computed cycle properties ===

    @property
    def earth_cycle(self) -> EarthCycle:
        """地球昼夜循环 / Earth Day/Night Cycle"""
        return EarthCycle()

    @property
    def steel_path(self) -> SteelPathOffering:
        """钢铁之路奖励轮换 / Steel Path Offering (pure computed)"""
        return SteelPathOffering()

    @property
    def cetus_cycle(self) -> CetusCycle:
        """夜灵平原昼夜循环 / Cetus (Plains of Eidolon) Cycle"""
        end_ms = self._get_bounties_end_date(SyndicateEnum.CetusSyndicate)
        return CetusCycle(end_ms)

    @property
    def cambion_cycle(self) -> CambionCycle:
        """魔胎之境循环 / Cambion Drift Cycle"""
        return CambionCycle(self.cetus_cycle)

    @property
    def vallis_cycle(self) -> VallisCycle:
        """奥布山谷冷暖循环 / Orb Vallis Cycle"""
        return VallisCycle()

    @property
    def duvalier_cycle(self) -> DuvalierCycle:
        """双衍王境情绪和当前奖励 / Duviri mood and active rewards."""
        now_ms = int(time.time() * 1000)
        choices = next(
            (
                entry.category_choices
                for entry in self.endless_xp_schedule
                if entry.category_choices
                and entry.activation is not None
                and entry.expiry is not None
                and entry.activation.time_millis <= now_ms < entry.expiry.time_millis
            ),
            self.endless_xp_choices,
        )
        # 复制奖励以保护缓存原文 / Copy rewards so translation preserves the cached source.
        return DuvalierCycle([choice.model_copy(deep=True) for choice in choices])

    @property
    def zariman_cycle(self) -> ZarimanCycle:
        """扎里曼轮换循环 / Zariman Rotation Cycle"""
        end_ms = self._get_bounties_end_date(SyndicateEnum.ZarimanSyndicate)
        return ZarimanCycle(end_ms)

    def _get_bounties_end_date(self, key: SyndicateEnum) -> int:
        """从 syndicate_missions 中获取指定集团的赏金结束时间（毫秒）

        对应 Java: WorldState.getBountiesEndDate(SyndicateEnum)

        Args:
            key: 目标集团枚举值

        Returns:
            毫秒时间戳，未找到时返回当前时间戳
        """
        for mission in self.syndicate_missions:
            if mission.tag == key and mission.expiry is not None:
                return mission.expiry.time_millis
        return int(time.time() * 1000)
