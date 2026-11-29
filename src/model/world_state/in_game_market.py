"""
InGameMarket Model / 游戏内商城首页模型

对应游戏机制: 游戏内商城（Market）首页的分类货架展示配置——每个
CategoryName 对应商城主页的一个货架分区，Items 是该分区展示的商品
路径列表。真实数据佐证：当前真实响应里出现过 NEW_PLAYER（新手推荐）
/SALE（促销）/NEW（新品）/COMMUNITY（社区）/POPULAR（热门）/
TENNOGEN（创意工坊皮肤）/HEIRLOOM（传家宝）/WISH_LIST（心愿单）/
PREMIUM_BUNDLES（超值礼包）这几个分区，和枚举定义一致。
不继承 BastWorldState，包含 LandingPage（嵌套类）、Category（嵌套类）、CategoryName（枚举）。

CategoryName 枚举成员: NEW_PLAYER, NEW, COMMUNITY, HEIRLOOM, TENNOGEN, SALE,
WISH_LIST, PREMIUM_BUNDLES, POPULAR, SEASONAL
"""
from __future__ import annotations

from enum import Enum

from pydantic import Field

from .base import BaseModelWithAlias


class CategoryName(Enum):
    """商城分类枚举 / Market Category Enum

    对应 Java: InGameMarket.CategoryName
    """
    NEW_PLAYER = "NEW_PLAYER"
    NEW = "NEW"
    COMMUNITY = "COMMUNITY"
    HEIRLOOM = "HEIRLOOM"
    TENNOGEN = "TENNOGEN"
    SALE = "SALE"
    WISH_LIST = "WISH_LIST"
    PREMIUM_BUNDLES = "PREMIUM_BUNDLES"
    POPULAR = "POPULAR"
    SEASONAL = "SEASONAL"
    QUICK_BUY = "QUICK_BUY"

    @classmethod
    def _missing_(cls, value):
        """未知分类名回退到 POPULAR。"""
        if isinstance(value, str):
            try:
                return cls[value]
            except KeyError:
                pass
        return cls.POPULAR


class InGameMarket(BaseModelWithAlias):
    """游戏内商城 / In-Game Market

    对应 Java: InGameMarket
    """

    class Category(BaseModelWithAlias):
        """商城分类 / Market Category

        Java: InGameMarket.Category
        """
        category_name: CategoryName | None = Field(default=None, alias="CategoryName")
        name: str | None = Field(default=None, alias="Name")
        icon: str | None = Field(default=None, alias="Icon")
        add_to_menu: bool | None = Field(default=None, alias="AddToMenu")
        items: list[str] = Field(default_factory=list, alias="Items")
    class LandingPage(BaseModelWithAlias):
        """商城首页 / Landing Page

        Java: InGameMarket.LandingPage
        """
        categories: list[InGameMarket.Category] = Field(default_factory=list, alias="Categories")
    landing_page: LandingPage | None = Field(default=None, alias="LandingPage")

