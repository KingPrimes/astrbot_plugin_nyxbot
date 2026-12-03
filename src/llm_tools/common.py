"""工具注册与结果格式 / AstrBot tool registration and result formatting."""
from __future__ import annotations

from collections.abc import Awaitable, Callable, Sequence
from datetime import UTC, datetime
from functools import partial, wraps
from inspect import Parameter, Signature, signature
from typing import TYPE_CHECKING, Any

import orjson
from pydantic import BaseModel

from astrbot.api import sp
from astrbot.api.event import AstrMessageEvent, filter
from astrbot.api.star import Context, Star

from ...registry import MAIN_MODULE, _patch_module, command_prefix
from ..init import init_ready
from ..model.world_state.base import DateField
from ..service.tool_jobs import ToolResult
from ..util.metadata import get_plugin_name

if TYPE_CHECKING:
    from ...main import NyxBotPlugin

type ToolHandler = Callable[..., Awaitable[str | ToolResult]]

# 只保存本插件的签名，宿主工具通过公开 Context 接口访问。
# Keep plugin-owned signatures and access host tools through the public Context API.
_TOOL_SIGNATURES: dict[str, Signature] = {}
_TOOL_OBJECTS = {
    "whisper": "get_trade_whisper",
    "gold_ducats": "get_gold_ducat_items",
    "silver_ducats": "get_silver_ducat_items",
    "analyse_riven": "analyze_riven",
    "market_home": "get_in_game_market",
    "sisters": "get_sisters_of_parvos",
    "clan_vault": "get_weekly_vault_bonus",
    "varzia": "get_varzia_inventory",
    "descendia": "get_descendia_schedule",
}


def configure_tools(context: Context) -> None:
    """用公开工具管理器完善参数契约 / Complete schemas through the public tool manager."""
    manager = context.get_llm_tool_manager()
    for name, parameters in _TOOL_SIGNATURES.items():
        registered = manager.get_func(name)
        if registered is None:
            raise RuntimeError(f"NyxBot tool was not registered: {name}")
        schema = registered.parameters
        properties = schema["properties"]
        required = [key for key in properties if parameters.parameters[key].default is Parameter.empty]
        if required:
            schema["required"] = required
        else:
            schema.pop("required", None)
        for key, prop in properties.items():
            if parameters.parameters[key].annotation in (int, "int"):
                prop["type"] = "integer"


def command_tool(handler: str) -> Callable[[ToolHandler], ToolHandler]:
    """复用原指令的启用状态与权限 / Honor the backing command's runtime permissions."""
    return partial(tool, command_handler=handler)


async def _command_error(plugin: Star, event: AstrMessageEvent, handler: str) -> str | None:
    """读取公开数据库和偏好接口中的指令权限 / Read command policy through public services."""
    names = ("_wf_group_handler", handler) if command_prefix else (handler,)
    overrides = await sp.global_get("alter_cmd", {})
    policies = overrides.get(get_plugin_name(), {})
    for name in names:
        record = await plugin.context.get_db().get_command_config(f"{MAIN_MODULE}_{name}")
        if record is not None and not record.enabled:
            return "对应指令已停用或不可用。"
        permission = policies.get(name, {}).get("permission", "member")
        permission_type = filter.PermissionType.__members__.get(permission.upper())
        if permission_type is None:
            return "对应指令的权限配置不可用。"
        guard = filter.PermissionTypeFilter(permission_type)
        if not guard.filter(event, plugin.context.get_config(umo=event.unified_msg_origin)):
            return "当前会话没有使用此指令的权限。"
    return None


def tool(func: ToolHandler, *, command_handler: str | None = None) -> ToolHandler:
    """与指令共用主模块归属，便于绑定与卸载 / Bind and unload tools with the plugin."""
    name = "llm_nyxbot_" + _TOOL_OBJECTS.get(func.__name__, f"get_{func.__name__}")
    parameters = signature(func)

    @wraps(func)
    async def ready(plugin: NyxBotPlugin, event: AstrMessageEvent, *args: Any, **kwargs: Any) -> str:
        async def query() -> str | ToolResult:
            if error := await plugin.wait_ready():
                return result({"tool": name, "status": "error", "code": "initialization_failed", "message": error})
            if command_handler and (error := await _command_error(plugin, event, command_handler)):
                return result({"tool": name, "status": "error", "code": "command_unavailable", "message": error})
            await init_ready()
            return await func(plugin, event, *args, **kwargs)

        try:
            bound = parameters.bind(plugin, event, *args, **kwargs)
        except TypeError as exc:
            return result({"tool": name, "status": "error", "code": "invalid_arguments", "message": str(exc)})
        arguments = {k: v for k, v in bound.arguments.items() if k not in ("self", "event")}
        return await plugin.tool_jobs.run(event, name, query, arguments)

    registered = filter.llm_tool(name=name)(_patch_module(ready))
    _TOOL_SIGNATURES[name] = parameters
    return registered


def _json_value(value: object) -> object:
    """保留服务层字段，时间统一用 UTC / Keep service fields and serialize timestamps in UTC."""
    if isinstance(value, DateField):
        return datetime.fromtimestamp(value.time_millis / 1000, UTC)
    if isinstance(value, BaseModel):
        return {key: v for key in type(value).model_fields if (v := getattr(value, key)) is not None}
    raise TypeError(f"Unsupported tool result type: {type(value).__name__}")


def result(value: object) -> str:
    """生成模型能直接读取的文本 / Return JSON text to the model."""
    return orjson.dumps(value, default=_json_value, option=orjson.OPT_NON_STR_KEYS).decode()


def page_result(items: Sequence[object], page: int, **details: object) -> str:
    """按条目分页，保留总数与下一页 / Page complete records with a continuation."""
    if isinstance(page, float) and page.is_integer():
        page = int(page)
    if type(page) is not int or page < 1:
        return "页码必须是从 1 开始的整数。"
    size = 10
    start = (page - 1) * size
    return result({
        **details, "page": page, "total": len(items), "items": items[start:start + size],
        "next_page": page + 1 if start + size < len(items) else None,
    })
