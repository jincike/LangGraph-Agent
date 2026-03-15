"""
MCP Server for LangGraph Agent Tools
Expose all registered tools via MCP protocol for direct Claude integration
"""

import asyncio
import json
import inspect
import sys
from typing import Any

from mcp.server import Server
from mcp.types import Tool, TextContent, CallToolResult
import mcp.types as types

# Add parent directory to path for imports
sys.path.insert(0, str(__file__).rsplit('/', 1)[0] + '/..')

from tools.registry import registry
from observability.logger import get_logger

logger = get_logger(__name__)


class MCPToolServer:
    """MCP Server wrapper for LangGraph tools"""

    def __init__(self, host: str = "127.0.0.1", port: int = 5000):
        self.server = Server("langgraph-mcp-server")
        self.host = host
        self.port = port
        self._setup_handlers()

    def _setup_handlers(self):
        """设置MCP服务器处理器"""
        
        @self.server.list_tools()
        async def list_tools():
            """列出所有可用工具"""
            tools = []
            for tool_func in registry.get_tools():
                tool_info = self._get_tool_schema(tool_func)
                tools.append(tool_info)
            return tools

        @self.server.call_tool()
        async def call_tool(name: str, arguments: dict) -> CallToolResult:
            """调用工具"""
            try:
                # 查找工具
                tool_func = None
                for func in registry.get_tools():
                    if func.__name__ == name:
                        tool_func = func
                        break

                if not tool_func:
                    return CallToolResult(
                        content=[TextContent(type="text", text=f"Tool '{name}' not found")],
                        is_error=True
                    )

                # 调用工具
                logger.info(f"MCP calling tool: {name} with args: {arguments}")
                result = tool_func(**arguments)
                logger.info(f"MCP tool result: {result}")

                return CallToolResult(
                    content=[TextContent(type="text", text=str(result))],
                    is_error=False
                )
            except Exception as e:
                logger.error(f"MCP tool error: {e}", exc_info=True)
                return CallToolResult(
                    content=[TextContent(type="text", text=f"Error: {str(e)}")],
                    is_error=True
                )

    def _get_tool_schema(self, func) -> Tool:
        """
        Convert Python function to MCP Tool schema
        """
        sig = inspect.signature(func)
        
        # 构建参数定义
        properties = {}
        required = []
        
        for param_name, param in sig.parameters.items():
            if param_name == "self":
                continue
            
            # 获取参数类型
            param_type = param.annotation if param.annotation != inspect.Parameter.empty else str
            
            # 转换为JSON schema类型
            if param_type == int:
                json_type = "integer"
            elif param_type == float:
                json_type = "number"
            elif param_type == bool:
                json_type = "boolean"
            else:
                json_type = "string"
            
            properties[param_name] = {
                "type": json_type,
                "description": f"Parameter {param_name}"
            }
            
            # 如果没有默认值，设为必需
            if param.default == inspect.Parameter.empty:
                required.append(param_name)
        
        return Tool(
            name=func.__name__,
            description=func.__doc__ or f"Execute {func.__name__}",
            inputSchema={
                "type": "object",
                "properties": properties,
                "required": required
            }
        )

    async def run(self):
        """运行MCP服务器"""
        logger.info(f"Starting MCP Server on {self.host}:{self.port}")
        await self.server.run_in_process()


if __name__ == "__main__":
    server = MCPToolServer()
    asyncio.run(server.run())
