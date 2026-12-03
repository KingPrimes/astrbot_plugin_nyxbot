"""Command registry with module path patching for AstrBot plugin handler discovery.

AstrBot's PluginManager discovers handlers by matching handler_module_path
against the main plugin module path (data.plugins.astrbot_plugin_nyxbot.main).
Handlers defined in separate files have a different __module__, so they won't
be discovered. This module provides decorators that patch __module__ to ensure
discovery works correctly.

AstrBot 插件管理器通过匹配 handler_module_path 与主插件模块路径来发现 Handler。
在独立文件中定义的 Handler 具有不同的 __module__，因此无法被发现。
本模块提供修补 __module__ 的装饰器，确保发现机制正常工作。

支持通过 wf_command_prefix 配置项自定义指令前缀：
- 前缀非空时（如 "wf"）：指令以 /wf help 形式触发
- 前缀为空时（默认）：指令以 /help 形式触发，无需前缀
"""

from __future__ import annotations

from collections.abc import AsyncGenerator, Callable
from functools import wraps
from inspect import isasyncgenfunction
from pathlib import Path
from typing import Any

import orjson

from astrbot.api import logger
from astrbot.api.event import AstrMessageEvent, filter
from astrbot.api.util import get_astrbot_data_path

from .src.util.framework_caps import BUTTON_ACTION_AVAILABLE

MAIN_MODULE = __name__.rsplit(".", 1)[0] + ".main"


def _patch_module(func):
    """Patch function's __module__ to the main module path.

    修补函数的 __module__ 为主模块路径，确保 Handler 可被 PluginManager 发现。
    """
    func.__module__ = MAIN_MODULE
    return func


def _ready_handler(func: Callable[..., Any]) -> Callable[..., AsyncGenerator[Any, None]]:
    """统一等待初始化，失败时给出可操作提示 / Gate commands on initialization with a reload hint."""
    @wraps(func)
    async def ready(plugin: Any, event: AstrMessageEvent, *args: Any, **kwargs: Any) -> AsyncGenerator[Any, None]:
        if error := await plugin.wait_ready():
            yield event.plain_result(error)
            return
        if isasyncgenfunction(func):
            async for result in func(plugin, event, *args, **kwargs):
                yield result
        elif (result := await func(plugin, event, *args, **kwargs)) is not None:
            yield result
    return _patch_module(ready)


def _button_action_filter(action_id: str | None = None):
    """取得 ``filter.button_action``，低版本 AstrBot 缺失时退化为空装饰器。

    按钮交互是较新的框架能力；缺失时帮助消息仍然能发文本，
    只是没有按钮，插件不应因此加载失败。能力探测结果统一取自
    ``src.util.framework_caps``（构建按钮的一侧用同一个标志，
    避免出现「组件在、回调装饰器缺」的版本发出点了没反应的死按钮）。
    """
    if not BUTTON_ACTION_AVAILABLE:
        logger.warning(
            "当前 AstrBot 不支持按钮交互（filter.button_action 缺失），"
            "帮助消息将不带按钮。"
        )
        return lambda func: func
    # BUTTON_ACTION_AVAILABLE 为真时 filter.button_action 必然存在
    return filter.button_action(action_id)


def _load_prefix_from_config() -> str:
    """Try to load wf_command_prefix from the plugin config file.

    尝试从插件配置文件中加载 wf_command_prefix。
    如果配置文件不存在或读取失败，返回默认值空字符串（无前缀）。
    """
    try:
        plugin_dir = Path(__file__).resolve().parent
        config_path = (Path(get_astrbot_data_path()) / "config") / f"{plugin_dir.name}_config.json"

        if config_path.exists():
            config = orjson.loads(config_path.read_text(encoding="utf-8-sig"))
            return str(config.get("wf_command_prefix", "")).strip()
    except orjson.JSONDecodeError:
        logger.warning(f"配置文件 JSON 解析失败: {config_path}")
    except Exception:
        logger.exception("读取配置文件时发生未知错误", exc_info=True)
    return ""  # Default: no prefix


class _PatchedRegisteringCommandable:
    """Wraps RegisteringCommandable to auto-patch __module__ on sub-commands.

    封装 RegisteringCommandable，自动修补子指令的 __module__。
    用于前缀非空时，指令以 /<prefix> <sub_command> 形式触发。
    """

    def __init__(self, registering):
        self._registering = registering

    def command(self, name=None, alias=None, **kwargs):
        """Register a sub-command with module path patching.

        注册子指令并自动修补模块路径。
        """
        def decorator(func):
            _patch_module(func)
            return self._registering.command(name, alias=alias, **kwargs)(_ready_handler(func))
        return decorator

    def group(self, name=None, alias=None, **kwargs):
        """Register a sub-command group with module path patching.

        注册子指令组并自动修补模块路径。
        """
        def decorator(func):
            _patch_module(func)
            result = self._registering.group(name, alias=alias, **kwargs)(func)
            return _PatchedRegisteringCommandable(result)
        return decorator

    def custom_filter(self, custom_type_filter, *args, **kwargs):
        """Register a custom filter with module path patching.

        注册自定义过滤器并自动修补模块路径。
        """
        def decorator(func):
            _patch_module(func)
            return self._registering.custom_filter(
                custom_type_filter, *args, **kwargs
            )(func)
        return decorator

    def button_action(self, action_id: str | None = None):
        """Register a button-click handler with module path patching.

        注册按钮回调处理器并自动修补模块路径。按钮回调不归属指令组，
        因此无论前缀如何都注册为全局（按 action_id 匹配）。
        """
        def decorator(func):
            _patch_module(func)
            return _button_action_filter(action_id)(_ready_handler(func))
        return decorator


class _PatchedTopLevelCommandable:
    """When prefix is empty, registers commands as top-level commands.

    当前缀为空时，将指令注册为顶级指令（无需前缀即可触发）。
    例如 /help 而非 /wf help。
    """

    def command(self, name=None, alias=None, **kwargs):
        """Register a top-level command with module path patching.

        注册顶级指令并自动修补模块路径。
        """
        def decorator(func):
            _patch_module(func)
            return filter.command(name, alias=alias, **kwargs)(_ready_handler(func))
        return decorator

    def group(self, name=None, alias=None, **kwargs):
        """Register a top-level command group with module path patching.

        注册顶级指令组并自动修补模块路径。
        """
        def decorator(func):
            _patch_module(func)
            result = filter.command_group(name, alias=alias, **kwargs)(func)
            return _PatchedRegisteringCommandable(result)
        return decorator

    def custom_filter(self, custom_type_filter, *args, **kwargs):
        """Register a custom filter with module path patching.

        注册自定义过滤器并自动修补模块路径。
        """
        def decorator(func):
            _patch_module(func)
            return filter.custom_filter(
                custom_type_filter, *args, **kwargs
            )(func)
        return decorator

    def button_action(self, action_id: str | None = None):
        """Register a button-click handler with module path patching.

        注册按钮回调处理器并自动修补模块路径（与指令前缀无关）。
        """
        def decorator(func):
            _patch_module(func)
            return _button_action_filter(action_id)(_ready_handler(func))
        return decorator


# --- Load command prefix from config / 从配置加载指令前缀 ---
command_prefix: str = _load_prefix_from_config()
"""当前指令前缀。为空表示无前缀，非空时作为指令组名。"""

# --- Command Groups / 指令组 ---

if command_prefix:
    # With prefix: use command group / 有前缀：使用指令组（如 /wf help）
    @_patch_module
    def _wf_group_handler(self, event: AstrMessageEvent):
        """Warframe 助手指令组"""

    wf = _PatchedRegisteringCommandable(
        filter.command_group(command_prefix)(_wf_group_handler)
    )
else:
    # No prefix: register as top-level commands / 无前缀：注册为顶级指令（如 /help）
    wf = _PatchedTopLevelCommandable()
