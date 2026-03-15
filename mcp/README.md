# MCP Server Setup Guide

这是一个 MCP (Model Context Protocol) Server，让 Claude 可以直接调用你的 LangGraph 工具。

## 快速开始

### 前置条件

```bash
pip install mcp
```

### 运行 MCP Server

```bash
# 进入项目根目录
cd /mnt/d/code/AIagent/LangGraph_demo

# 运行 MCP Server
python mcp/server.py
```

## 配置 Claude

### 方式 1：本地 Claude 桌面应用（推荐）

1. **找到 Claude 配置文件**

   - **Windows**: `%APPDATA%\Claude\claude_desktop_config.json`
   - **macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
   - **Linux**: `~/.config/Claude/claude_desktop_config.json`

2. **编辑配置文件**，添加你的 MCP Server：

```json
{
  "mcpServers": {
    "langgraph": {
      "command": "python",
      "args": ["/mnt/d/code/AIagent/LangGraph_demo/mcp/server.py"]
    }
  }
}
```

**Windows 用户**（如果从 Windows 上的 Claude 调用 WSL 中的服务器）：
```json
{
  "mcpServers": {
    "langgraph": {
      "command": "wsl",
      "args": ["python", "/mnt/d/code/AIagent/LangGraph_demo/mcp/server.py"]
    }
  }
}
```

3. **重启 Claude 桌面应用**

4. **验证连接**：在 Claude 聊天窗口右下角应该会看到一个 🔌 图标，表示 MCP 已连接

## 可用工具

当 MCP Server 连接后，Claude 可以使用以下工具：

### 1. `calculator(expr: str) -> str`
计算数学表达式

**例子**：
```
Claude: "帮我计算 2 + 3 * 4"
→ calculator("2 + 3 * 4")
→ 14
```

### 2. `multiply_fun(a: int, b: int) -> int`
调用 C++ 后端乘法服务

**例子**：
```
Claude: "请计算 12 × 8"
→ multiply_fun(12, 8)
→ 96
```

### 3. `create_mission(name: str) -> str`
创建新的任务

**例子**：
```
Claude: "创建一个名叫 'Daily Backup' 的任务"
→ create_mission("Daily Backup")
→ success
```

## 文件说明

| 文件 | 说明 |
|------|------|
| `server.py` | 主 MCP Server 实现（Stdio 传输，推荐使用） |
| `async_server.py` | 备用的异步服务器实现 |
| `README.md` | 本文档 |

## 扩展新工具

如果要添加新工具给 Claude 使用，只需在 `tools/` 中创建新文件并添加 `@register_tool` 装饰器：

```python
from tools.registry import register_tool

@register_tool
def my_new_tool(param1: str, param2: int) -> str:
    """
    Tool description for Claude
    """
    return f"Result: {param1} {param2}"
```

运行 MCP Server，新工具会自动注册！

## 故障排查

### 1. `ModuleNotFoundError: No module named 'mcp'`

```bash
pip install mcp
```

### 2. Claude 看不到 MCP 工具

- 检查配置文件路径是否正确
- 确保 Python 路径指向正确的虚拟环境
- 重启 Claude 应用

### 3. 调用工具时出错

- 检查后端服务（C++ 服务）是否运行（对于 `multiply_fun`）
- 查看日志文件确认错误信息
- 确保所有依赖已正确安装

### 4. WSL 中运行但 Windows Claude 找不到

使用 WSL 命令运行：
```json
{
  "mcpServers": {
    "langgraph": {
      "command": "wsl",
      "args": ["python", "/mnt/d/code/AIagent/LangGraph_demo/mcp/server.py"]
    }
  }
}
```

## 安全考虑

- MCP Server 通过 stdio 与 Claude 通信，仅限本地使用
- 不要暴露敏感信息到工具的返回值中
- 确保后端 C++ 服务有适当的访问控制

## MCP 协议概览

MCP（Model Context Protocol）是由 Anthropic 定义的协议，用于标准化 AI 模型与外部工具/数据源的通信。

本 Server 暴露的工具可以通过 MCP protocol 被 Claude 直接调用，无需额外的 HTTP 层封装。
