#!/usr/bin/env python3
"""
MCP Server for LangGraph Agent - Stdio Transport
"""

import asyncio
import inspect
import sys

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import TextContent, CallToolResult
import mcp.types as types

# Add parent directory to path for imports
sys.path.insert(0, str(__file__).rsplit('/', 1)[0] + '/..')

from tools.registry import registry
from observability.logger import get_logger

logger = get_logger(__name__)

# Create server
server = Server("langgraph-agent")


@server.list_tools()
async def list_tools() -> list[types.Tool]:
    """List all available tools"""
    tools = []
    
    for tool_func in registry.get_tools():
        sig = inspect.signature(tool_func)
        properties = {}
        required = []
        
        for param_name, param in sig.parameters.items():
            if param_name == "self":
                continue
            
            param_type = param.annotation if param.annotation != inspect.Parameter.empty else str
            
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
            
            if param.default == inspect.Parameter.empty:
                required.append(param_name)
        
        tool = types.Tool(
            name=tool_func.__name__,
            description=tool_func.__doc__ or f"Execute {tool_func.__name__}",
            inputSchema={
                "type": "object",
                "properties": properties,
                "required": required
            }
        )
        tools.append(tool)
        logger.info(f"Registered MCP tool: {tool_func.__name__}")
    
    return tools


@server.call_tool()
async def call_tool(name: str, arguments: dict) -> CallToolResult:
    """Execute a tool"""
    try:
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
        
        logger.info(f"MCP calling tool: {name} with args: {arguments}")
        result = tool_func(**arguments)
        logger.info(f"MCP tool '{name}' result: {result}")
        
        return CallToolResult(
            content=[TextContent(type="text", text=str(result))],
            is_error=False
        )
    except Exception as e:
        logger.error(f"MCP tool '{name}' error: {e}", exc_info=True)
        return CallToolResult(
            content=[TextContent(type="text", text=f"Error calling {name}: {str(e)}")],
            is_error=True
        )


async def main():
    """Run the MCP server"""
    logger.info("Starting LangGraph MCP Server on stdio")
    async with stdio_server(server) as streams:
        logger.info("MCP Server ready, listening on stdio")
        await streams.wait()


if __name__ == "__main__":
    asyncio.run(main())
