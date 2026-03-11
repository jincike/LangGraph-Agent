from typing import Callable, Dict, List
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
            self._tools.append(func)
            self._metadata[func.__name__] = metadata
            logger.info(f"Registered tool: {func.__name__} (category: {category})")
            return func
        return decorator

    def get_tools(self, category: str = None) -> List[Callable]:
        """获取工具列表"""
        if not category:
            return [t for t in self._tools if self._metadata[t.__name__].enabled]
        return [t for t in self._tools
                if self._metadata[t.__name__].category == category
                and self._metadata[t.__name__].enabled]

    def get_metadata(self, tool_name: str) -> ToolMetadata:
        """获取工具元数据"""
        return self._metadata.get(tool_name)


# 全局注册中心
registry = ToolRegistry()

# 向后兼容
TOOLS = registry._tools
register_tool = lambda func: registry.register()(func)