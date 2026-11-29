"""
LibraryInfo Model / 图书馆信息模型

对应游戏机制: 推测关联"解剖圣所"（Sanctum Anatomica，Dante Unbound
更新引入、深层科研 Deep Archimedea 的解锁地点）内一处名为"The
Library（图书馆）"的区域/解谜房间，和 Albrecht Entrati 的实验室
主题相关。真实数据佐证：last_completed_target_type 当前值为
"/Lotus/Types/Game/Library/Targets/Research7Target"，路径里明确
含 Library/Targets/ResearchXTarget 字样。
未查实的部分：没有找到逐字段说明"研究目标"（Research Target）具体
对应的玩法细节（扫描/解密/试炼？），以上关联仅为路径字符串 + 解剖
圣所背景推断，不是确凿结论，以后发现新证据应随时更正。
不继承 BastWorldState，仅含 LastCompletedTargetType 字段。
"""
from __future__ import annotations

from pydantic import Field

from .base import BaseModelWithAlias


class LibraryInfo(BaseModelWithAlias):
    """图书馆信息 / Library Info（关联推测见模块 docstring）

    对应游戏机制: 不继承 BastWorldState
    """

    last_completed_target_type: str | None = Field(default=None, alias="LastCompletedTargetType")

