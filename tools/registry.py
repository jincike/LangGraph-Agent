from typing import Callable, Dict, List, Optional
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)


@dataclass
class ToolMetadata:
    """工具元数据"""
    name: str
    category: str
    description: str
    version: str = "1.0"
    enabled: bool = True


class ToolRegistry:
    """工具注册中心"""

    def __init__(self):
        self._tools: List[Callable] = []
        self._metadata: Dict[str, ToolMetadata] = {}

    def register(self, category: str = "general", version: str = "1.0"):
        """注册工具装饰器"""
        def decorator(func: Callable):
            metadata = ToolMetadata(
                name=func.__name__,
                category=category,
                description=func.__doc__ or "",
                version=version
            )
            # 避免重复注册同名工具（常见于热重载/重复 import）
            existing_index = next(
                (idx for idx, tool in enumerate(self._tools) if tool.__name__ == func.__name__),
                None,
            )
            if existing_index is None:
                self._tools.append(func)
            else:
                self._tools[existing_index] = func
            self._metadata[func.__name__] = metadata
            logger.info(f"Registered tool: {func.__name__} (category: {category})")
            return func
        return decorator

    def get_tools(self, category: Optional[str] = None) -> List[Callable]:
        """获取工具列表"""
        if not category:
            return [t for t in self._tools if self._metadata[t.__name__].enabled]
        return [t for t in self._tools
                if self._metadata[t.__name__].category == category
                and self._metadata[t.__name__].enabled]

    def get_metadata(self, tool_name: str) -> Optional[ToolMetadata]:
        """获取工具元数据"""
        return self._metadata.get(tool_name)

    def set_enabled(self, tool_name: str, enabled: bool) -> bool:
        """启用/禁用工具。返回是否找到该工具。"""
        metadata = self._metadata.get(tool_name)
        if metadata is None:
            return False
        metadata.enabled = enabled
        return True


# 全局注册中心
registry = ToolRegistry()

# 向后兼容：保持旧代码中 `TOOLS` 的读取方式
TOOLS = registry._tools


def register_tool(func: Callable = None, *, category: str = "general", version: str = "1.0"):
    """
    向后兼容的注册装饰器，支持两种写法：
    - @register_tool
    - @register_tool(category="math", version="2.0")
    """
    decorator = registry.register(category=category, version=version)
    if func is None:
        return decorator
    return decorator(func)
