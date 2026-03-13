# backend_server 设计文档

## 1. 整体架构

```
Python Agent (LangGraph)
        │
        ├── gRPC call (port 50051)  ──▶  src/grpc_server.cpp  ─┐
        │                                 (协议适配层)          │
        │                                                       ├──▶ src/service_impl.cpp
        └── HTTP call (port 9001)   ──▶  src/crow_server.cpp  ─┘    (业务逻辑层)
                                          (协议适配层)
                                          │
                                    cpp_service_server (同一进程，两个线程)
                                          │
                                    main.cpp  (入口，启动双线程)
```

### 三层架构

C++ 后端采用分层设计，职责清晰：

1. **业务逻辑层** (`src/service_impl.cpp/h`)
   - 实现核心业务逻辑：`add_impl()`, `multiply_impl()`, `create_mission_impl()`
   - 管理共享状态（如 `mission_counter`）
   - 与通信协议无关，可被多种协议复用

2. **协议适配层**
   - `src/grpc_server.cpp` - gRPC 协议处理（序列化/反序列化 Protobuf）
   - `src/crow_server.cpp` - HTTP 协议处理（JSON 解析/生成）
   - 调用业务逻辑层函数，返回结果

3. **入口层** (`main.cpp`)
   - 启动两个线程分别运行 gRPC 和 HTTP 服务

### 协议选择

- Python 侧 `USE_GRPC=true` 时走 gRPC（生产推荐，性能更好）
- `USE_GRPC=false` 时走 Crow HTTP（调试方便 / 不便安装 gRPC 客户端时）

---

## 2. 依赖安装

### 系统依赖（Ubuntu / Debian）

```bash
# Protobuf + gRPC C++ 开发包 + protoc-grpc 插件
sudo apt-get update
sudo apt-get install -y \
    libprotobuf-dev protobuf-compiler \
    libgrpc++-dev libgrpc-dev \
    protobuf-compiler-grpc \
    libasio-dev

# Crow HTTP 框架（header-only，由 CMake FetchContent 自动下载，无需手动安装）

# Python gRPC 工具（用于生成 Python stub）
pip install grpcio grpcio-tools
```

### 通过 vcpkg 安装（跨平台）

```bash
vcpkg install grpc protobuf crow
# cmake 时追加：-DCMAKE_TOOLCHAIN_FILE=<vcpkg_root>/scripts/buildsystems/vcpkg.cmake
```

---

## 3. gRPC 在 C++ 中的工作方式

### 3.1 Proto 定义驱动一切

`proto/service.proto` 是唯一的接口契约：

```protobuf
service CppService {
    rpc Add(AddRequest)                     returns (AddResponse);
    rpc Multiply(MultiplyRequest)           returns (MultiplyResponse);
    rpc CreateMission(CreateMissionRequest) returns (CreateMissionResponse);
}
```

CMake 的 `add_custom_command` 在构建时调用 `protoc` + `grpc_cpp_plugin` 自动生成两组文件：

| 生成文件 | 内容 |
|---|---|
| `service.pb.h / .cc` | 消息类（`AddRequest`、`AddResponse` 等）的序列化代码 |
| `service.grpc.pb.h / .cc` | `CppService::Service`（服务端基类）和 `CppService::Stub`（客户端存根） |

---

### 3.2 服务端实现模式

**业务逻辑层** (`src/service_impl.cpp`)：

```cpp
int32_t add_impl(int32_t a, int32_t b) {
    return a + b;
}
```

**协议适配层** (`src/grpc_server.cpp`)：

```cpp
class CppServiceImpl final : public CppService::Service {
    Status Add(ServerContext* ctx,
               const AddRequest* req,
               AddResponse* resp) override {
        int32_t result = add_impl(req->a(), req->b());  // 调用业务逻辑
        resp->set_result(result);
        return Status::OK;
    }
};
```

**服务器启动**：

```cpp
ServerBuilder builder;
builder.AddListeningPort(address, grpc::InsecureServerCredentials());
builder.RegisterService(&service);
std::unique_ptr<Server> server(builder.BuildAndStart());
server->Wait();   // 内部线程池处理并发请求
```

### 3.3 并发安全

业务逻辑层的 `mission_counter` 使用 `std::atomic<int32_t>`，保证多线程并发调用时自增无数据竞争。两个协议适配层（gRPC 和 HTTP）共享同一个计数器状态。

---

## 4. Crow HTTP 服务

`src/crow_server.cpp` 提供 REST 接口，端点与 Python `HttpServiceClient` 一一对应：

| 端点 | 方法 | 参数 | 响应 JSON |
|---|---|---|---|
| `/add` | GET | `?a=X&b=Y` | `{"result": N}` |
| `/multiply` | GET | `?a=X&b=Y` | `{"result": N}` |
| `/mission` | POST | body `{"name":"..."}` | `{"status":"success","id":N}` |

入口函数 `crow_http_main(int port)` 默认监听 9001，由 `main.cpp` 在主线程调用。

---

## 5. 接口一览

### gRPC（port 50051）

| RPC | 请求字段 | 响应字段 | 说明 |
|---|---|---|---|
| `Add` | `a: int32, b: int32` | `result: int32` | 整数加法 |
| `Multiply` | `a: int32, b: int32` | `result: int32` | 整数乘法 |
| `CreateMission` | `name: string` | `status: string, id: int32` | 创建任务，返回自增 ID |

### HTTP（port 9001）

同上表，协议换为 REST，参数通过 query string / JSON body 传递。

---

## 6. 构建流程

```bash
mkdir out && cd out
cmake ..
cmake --build .
```

```
cmake ..
    └─ protoc 生成 service.pb.cc / service.grpc.pb.cc
cmake --build .
    └─ 编译 main.cpp + service_impl.cpp + grpc_server.cpp + crow_server.cpp + 生成代码
    └─ 链接 grpc++ + protobuf + Crow → cpp_service_server
```

### 启动

```bash
./cpp_service_server                        # gRPC:50051 + HTTP:9001（默认）
./cpp_service_server 0.0.0.0:50052 9002     # 自定义 gRPC 地址和 HTTP 端口
```

### 验证

```bash
# HTTP 接口
curl "http://localhost:9001/add?a=3&b=4"
curl "http://localhost:9001/multiply?a=3&b=4"
curl -X POST http://localhost:9001/mission \
     -H "Content-Type: application/json" \
     -d '{"name":"test"}'

# gRPC（需要 grpcurl）
grpcurl -plaintext -d '{"a":3,"b":4}' localhost:50051 cpp_service.CppService/Add
```

---

## 7. 扩展新接口的步骤

### 添加新工具的流程

1. **在 `proto/service.proto` 中定义接口**
   ```protobuf
   message NewToolRequest { ... }
   message NewToolResponse { ... }
   service CppService {
       rpc NewTool(NewToolRequest) returns (NewToolResponse);
   }
   ```

2. **在 `src/service_impl.h` 中声明业务函数**
   ```cpp
   ReturnType new_tool_impl(ParamType param);
   ```

3. **在 `src/service_impl.cpp` 中实现业务逻辑**
   ```cpp
   ReturnType new_tool_impl(ParamType param) {
       // 业务逻辑实现
   }
   ```

4. **在 `src/grpc_server.cpp` 中添加 gRPC 适配**
   ```cpp
   Status NewTool(ServerContext* ctx,
                  const NewToolRequest* req,
                  NewToolResponse* resp) override {
       auto result = new_tool_impl(req->param());
       resp->set_result(result);
       return Status::OK;
   }
   ```

5. **在 `src/crow_server.cpp` 中添加 HTTP 路由**
   ```cpp
   CROW_ROUTE(app, "/new_tool")
   ([](const crow::request& req) {
       auto result = new_tool_impl(param);
       crow::json::wvalue res;
       res["result"] = result;
       return crow::response(res);
   });
   ```

6. **重新构建**
   ```bash
   cd out && cmake --build .
   ```

7. **Python 侧重新生成 stub**（如果使用 gRPC）
   ```bash
   python -m grpc_tools.protoc ...
   ```

### 优势

采用三层架构后，业务逻辑只需实现一次，两种协议自动复用，避免代码重复。
