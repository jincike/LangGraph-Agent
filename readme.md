# LangGraph 企业级 Agent 架构

基于 LangGraph 的企业级 Agent 系统，支持调用 C++ 后端服务。

## 特性

- ✅ 配置管理：基于 Pydantic Settings 的环境变量管理
- ✅ 错误处理：自动重试机制和错误恢复
- ✅ 状态管理：增强的状态追踪和会话管理
- ✅ 工具注册：灵活的工具注册和分类系统
- ✅ 可观测性：结构化日志和 LangSmith 追踪
- ✅ 循环支持：多轮对话和工具调用
- ✅ 安全性：移除 eval，使用安全的表达式解析
- ✅ API 接口：FastAPI RESTful API
- ✅ 测试框架：完整的单元测试

## 项目结构

```
LangGraph_demo/
├── agent/              # Agent 核心逻辑
│   ├── graph.py       # Graph 定义
│   ├── nodes.py       # 节点实现
│   └── state.py       # 状态定义
├── api/               # FastAPI 接口
│   └── main.py
├── client/            # 客户端
│   ├── base_client.py # 基础客户端
│   ├── cpp_client.py  # C++ 服务客户端
│   └── rpc_client.py
├── config/            # 配置
│   ├── settings.py    # 统一配置
│   └── llm_config.py
├── observability/     # 可观测性
│   ├── logger.py      # 日志
│   └── tracer.py      # 追踪
├── tools/             # 工具
│   ├── registry.py    # 工具注册
│   ├── cpp_add_tool.py
│   └── multiply_tool.py
├── tests/             # 测试
├── .env.example       # 环境变量示例
└── requirements.txt   # 依赖
```

## 快速开始

### 1. 安装依赖

```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. 配置环境变量

```bash
cp .env.example .env
# 编辑 .env 文件，配置 LLM 和服务地址
```

### 3. 启动 C++ 后端服务

```bash
python cpp_backend/fack_cpp_server.py
```

### 4. 运行 Agent

**CLI 模式：**
```bash
export PYTHONIOENCODING=utf-8
PYTHONUTF8=1 python main.py
```

**API 模式：**
```bash
python api/main.py
# 访问 http://localhost:8000/docs
```

### 5. 运行测试

```bash
pytest tests/
```

## API 使用

```bash
curl -X POST "http://localhost:8000/agent/invoke" \
  -H "Content-Type: application/json" \
  -d '{"message": "计算3*6", "session_id": "test-123"}'
```

## 配置说明

在 `.env` 文件中配置：

- `LLM_MODEL`: LLM 模型名称
- `LLM_BASE_URL`: LLM API 地址
- `LLM_API_KEY`: API 密钥
- `CPP_SERVICE_URL`: C++ 服务地址
- `LOG_LEVEL`: 日志级别（INFO/DEBUG/WARNING）
- `LANGCHAIN_TRACING_V2`: 是否启用 LangSmith 追踪

## 架构特点

### 1. 配置管理
使用 Pydantic Settings 统一管理配置，支持环境变量和 .env 文件。

### 2. 错误处理
- 自动重试机制（Tenacity）
- 错误恢复节点
- 错误计数和限制

### 3. 状态管理
- 消息历史追踪
- 迭代计数
- 会话管理

### 4. 工具系统
- 灵活的工具注册
- 工具元数据管理
- 分类和版本控制

### 5. 可观测性
- 结构化日志
- LangSmith 追踪支持
- 请求追踪

### 6. 安全性
- 移除 eval，使用 AST 解析
- 输入验证
- 错误边界

## 开发指南

### 添加新工具

```python
from tools.registry import registry

@registry.register(category="math", version="1.0")
def my_tool(x: int) -> int:
    """工具描述"""
    return x * 2
```

### 自定义节点

```python
def custom_node(state):
    # 处理逻辑
    return {"messages": [...]}

# 在 graph.py 中添加
builder.add_node("custom", custom_node)
```