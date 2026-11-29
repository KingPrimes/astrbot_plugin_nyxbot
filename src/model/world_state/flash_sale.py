"""
FlashSale Model / 限时促销商品模型（"闪购"为沿用译名）

对应游戏机制: 游戏内商城（Market）里对单个物品的限时调价/上下架配置，
不是一个有专属名字的独立玩法——灰机wiki 和官方 wiki 均未查到
"Flash Sale" 的逐字段机制说明，这里只是按字面意思沿用"闪购"这个
意译，不代表官方中文客户端一定用这个译名，仅供参考。
真实数据佐证（103 条，当前确实在用）：TypeName 为商城物品路径；
PremiumOverride/RegularOverride 是白金/信用点价格覆盖；BogoBuy/
BogoGet 是买 N 送 M 机制；SupporterPack 标记是否支持者包；
StartDate/EndDate 控制该条促销的生效区间。
不继承 BastWorldState（原始 JSON 无 _id/Activation/Expiry 字段，
用 StartDate/EndDate 表示时间区间，命名体系和 BastWorldState 不同）。
"""
from __future__ import annotations

from pydantic import Field

from .base import BaseModelWithAlias, DateField


class FlashSale(BaseModelWithAlias):
    """限时促销商品 / Flash Sale（商城限时调价，非独立玩法）

    对应游戏机制: 不继承 BastWorldState
    """

    bogo_buy: int | None = Field(default=None, alias="BogoBuy")
    bogo_get: int | None = Field(default=None, alias="BogoGet")
    daily_sale_generated: bool | None = Field(default=None, alias="DailySaleGenerated")
    discount: int | None = Field(default=None, alias="Discount")
    end_date: DateField | None = Field(default=None, alias="EndDate")
    hide_from_market: bool | None = Field(default=None, alias="HideFromMarket")
    premium_override: int | None = Field(default=None, alias="PremiumOverride")
    regular_override: int | None = Field(default=None, alias="RegularOverride")
    show_in_market: bool | None = Field(default=None, alias="ShowInMarket")
    start_date: DateField | None = Field(default=None, alias="StartDate")
    supporter_pack: bool | None = Field(default=None, alias="SupporterPack")
    type_name: str | None = Field(default=None, alias="TypeName")

