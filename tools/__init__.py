"""Tool package bootstrap utilities."""

from importlib import import_module
from typing import Iterable

_DEFAULT_TOOL_MODULES = (
    "tools.calculator_tool",
    "tools.mission_tool",
    "tools.multiply_tool",
)


def load_builtin_tools(extra_modules: Iterable[str] = ()) -> None:
    """
    显式加载并注册内置工具。
    这样可以避免仅 import tools 包时触发重副作用初始化。
    """
    for module_name in (*_DEFAULT_TOOL_MODULES, *tuple(extra_modules)):
        import_module(module_name)
