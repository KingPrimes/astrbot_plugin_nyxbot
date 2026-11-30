"""工具注册与结果格式 / AstrBot tool registration and result formatting."""
from __future__ import annotations

from collections.abc import Awaitable, Callable, Sequence
from datetime import UTC, datetime
from functools import partial, wraps
from inspect import Parameter, signature
from typing import TYPE_CHECKING, Any

import orjson
from pydantic import BaseModel

from astrbot.api.event import AstrMessageEvent, filter
from astrbot.api.star import Star
from astrbot.core.provider.register import llm_tools
from astrbot.core.star.star_handler import star_handlers_registry

from ...registry import MAIN_MODULE, _patch_module, command_prefix
from ..init import init_ready
from ..model.world_state.base import DateField
from ..service.tool_jobs import ToolResult

if TYPE_CHECKING:
    from ...main import NyxBotPlugin

type ToolHandler = Callable[..., Awaitable[str | ToolResult]]


def command_tool(handler: str) -> Callable[[ToolHandler], ToolHandler]:
    """复用原指令的启用状态与权限 / Honor the backing command's runtime permissions."""
    return partial(tool, command_handler=handler)


def _command_error(plugin: Star, event: AstrMessageEvent, handler: str) -> str | None:
    """检查指令组与子指令的实时权限 / Check live permissions on the group and command."""
    names = ("_wf_group_handler", handler) if command_prefix else (handler,)
    for name in names:
        metadata = star_handlers_registry.get_handler_by_full_name(f"{MAIN_MODULE}_{name}")
        if not metadata or not metadata.enabled:
            return "对应指令已停用或不可用。"
        for guard in metadata.event_filters:
            if isinstance(guard, filter.PermissionTypeFilter):
                config = plugin.context.get_config(umo=event.unified_msg_origin)
                if not guard.filter(event, config):
                    return "当前会话没有使用此指令的权限。"
    return None


def tool(func: ToolHandler, *, command_handler: str | None = None) -> ToolHandler:
    """与指令共用主模块归属，便于绑定与卸载 / Bind and unload tools with the plugin."""
    name = f"nyxbot_{func.__name__}"
    parameters = signature(func)

    @wraps(func)
    async def ready(plugin: NyxBotPlugin, event: AstrMessageEvent, *args: Any, **kwargs: Any) -> str:
        async def query() -> str | ToolResult:
            if command_handler and (error := _command_error(plugin, event, command_handler)):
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
    # 补齐宿主装饰器生成的 schema / Complete the schema built by the host decorator.
    registered_tool = llm_tools.get_func(name)
    assert registered_tool is not None
    schema = registered_tool.parameters
    properties = schema["properties"]
    required = [key for key in properties if parameters.parameters[key].default is Parameter.empty]
    if required:
        schema["required"] = required
    for key, prop in properties.items():
        if parameters.parameters[key].annotation in (int, "int"):
            prop["type"] = "integer"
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
