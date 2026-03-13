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
LangGraph-Agent/
├── agent/              # Agent 核心逻辑
│   ├── graph.py       # Graph 定义
│   ├── nodes.py       # 节点实现
│   └── state.py       # 状态定义
├── api/               # FastAPI 接口
│   └── main.py
├── client/            # 客户端
│   ├── base_client.py        # 基础客户端
│   ├── service_client.py     # 客户端工厂
│   ├── grpc_service_client.py
│   ├── http_service_client.py
│   └── generated/            # gRPC Python 桩代码（可由脚本生成）
├── config/            # 配置
│   ├── settings.py    # 统一配置
│   └── llm_config.py
├── observability/     # 可观测性
│   ├── logger.py      # 日志
│   └── tracer.py      # 追踪
├── tools/             # 工具
│   ├── registry.py    # 工具注册
│   ├── calculator_tool.py
│   ├── multiply_tool.py
│   └── mission_tool.py
├── backend_server/    # C++ 后端服务
│   ├── src/
│   │   ├── service_impl.cpp  # 业务逻辑层
│   │   ├── grpc_server.cpp   # gRPC 协议适配
│   │   └── crow_server.cpp   # HTTP 协议适配
│   ├── proto/
│   │   └── service.proto     # gRPC 接口定义
│   ├── main.cpp              # 入口
│   └── CMakeLists.txt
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

**安装系统依赖（Ubuntu / Debian）：**

```bash
sudo apt-get install -y \
    libprotobuf-dev protobuf-compiler \
    libgrpc++-dev libgrpc-dev \
    protobuf-compiler-grpc \
    libasio-dev
```

> Crow 由 CMake FetchContent 在构建时自动下载，无需手动安装。

**编译：**

```bash
cd backend_server
mkdir -p out && cd out
cmake ..
cmake --build .
```

**启动（同时监听 gRPC:50051 和 HTTP:9001）：**

```bash
./cpp_service_server
```

> 详细说明见 [backend_server/README.md](backend_server/README.md)

### 4. 运行 Agent

如果你使用 gRPC（`USE_GRPC=true`），首次运行前需生成 Python 桩代码：

```bash
python scripts/generate_proto.py
```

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
python -m pytest tests/
```

默认仅运行单元测试；集成测试（需要真实 LLM 与后端服务）可通过环境变量开启：

```bash
RUN_INTEGRATION_TESTS=1 python -m pytest tests/test_agent.py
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

### 1. C++ 后端三层架构

- **业务逻辑层**：`service_impl.cpp` 实现核心算法，与协议无关
- **协议适配层**：`grpc_server.cpp` 和 `crow_server.cpp` 分别处理 gRPC 和 HTTP 协议
- **双协议支持**：同一进程同时提供 gRPC（高性能）和 HTTP（易调试）接口
- **状态共享**：两种协议共享业务状态（如 `mission_counter`）

### 2. 配置管理

使用 Pydantic Settings 统一管理配置，支持环境变量和 .env 文件。

### 3. 错误处理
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

以添加 `get_resource` 工具为例，展示完整流程：

**步骤 1：创建工具文件**

在 `tools/` 目录创建 `get_resource_tool.py`：

```python
from tools.registry import register_tool
from observability.logger import get_logger

logger = get_logger(__name__)

@register_tool
def get_resource(resource_id: int) -> str:
    """
    获取资源信息

    Args:
        resource_id: 资源ID
    """
    try:
        logger.info(f"get_resource called with id={resource_id}")
        # 实现业务逻辑（可调用后端服务）
        result = f"Resource-{resource_id}"
        logger.info(f"get_resource success: {result}")
        return result
    except Exception as e:
        logger.error(f"get_resource error: {e}")
        raise
```

**步骤 2：注册工具**

在 `tools/__init__.py` 的 `_DEFAULT_TOOL_MODULES` 中追加模块：

```python
_DEFAULT_TOOL_MODULES = (
    "tools.calculator_tool",
    "tools.mission_tool",
    "tools.multiply_tool",
    "tools.get_resource_tool",  # 新增
)
```

**步骤 3：测试工具**

```bash
python main.py
# 输入: 获取资源123的信息
```

**（可选）步骤 4：扩展后端服务**

如需调用 C++ 后端，参考 [backend_server/README.md](backend_server/README.md)：
1. 在 `service_impl.cpp` 添加业务逻辑
2. 在 `grpc_server.cpp` 和 `crow_server.cpp` 添加协议适配
3. 在 Python 工具中通过 `ServiceClient` 调用

### 自定义节点

```python
def custom_node(state):
    # 处理逻辑
    return {"messages": [...]}

# 在 graph.py 中添加
builder.add_node("custom", custom_node)
```
