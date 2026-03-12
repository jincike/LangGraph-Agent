# cpp_backend 设计文档

## 1. 整体架构

```
Python Agent (LangGraph)
        │  gRPC call (port 50051)
        ▼
cpp_service_server  (C++ 进程)
        │
        ├── main.cpp               入口，透传 argc/argv
        └── src/grpc_server.cpp    服务实现 + 启动逻辑
```

C++ 后端作为独立进程运行，Python 侧通过 gRPC stub 发起远程调用，C++ 负责执行计算密集型或需要原生性能的逻辑。

---

## 2. gRPC 在 C++ 中的工作方式

### 2.1 Proto 定义驱动一切

`proto/service.proto` 是唯一的接口契约：

```protobuf
service CppService {
    rpc Add(AddRequest)                    returns (AddResponse);
    rpc Multiply(MultiplyRequest)          returns (MultiplyResponse);
    rpc CreateMission(CreateMissionRequest) returns (CreateMissionResponse);
}
```

CMake 的 `add_custom_command` 在构建时调用 `protoc` + `grpc_cpp_plugin` 自动生成两组文件：

| 生成文件 | 内容 |
|---|---|
| `service.pb.h / .cc` | 消息类（`AddRequest`、`AddResponse` 等）的序列化代码 |
| `service.grpc.pb.h / .cc` | `CppService::Service`（服务端基类）和 `CppService::Stub`（客户端存根） |

---

### 2.2 服务端三步模式

`src/grpc_server.cpp` 完整演示了服务端的标准写法：

**第一步：继承生成的 Service 基类，override 每个 RPC**

```cpp
class CppServiceImpl final : public CppService::Service {
    Status Add(ServerContext* ctx,
               const AddRequest* req,
               AddResponse* resp) override {
        resp->set_result(req->a() + req->b());
        return Status::OK;           // 返回 OK 或错误状态
    }
};
```

每个方法签名固定为 `Status Foo(ServerContext*, const XxxRequest*, XxxResponse*)`，框架负责网络收发和序列化，业务代码只需读 `req`、写 `resp`。

**第二步：用 ServerBuilder 组装服务器**

```cpp
ServerBuilder builder;
builder.AddListeningPort(address, grpc::InsecureServerCredentials());
builder.RegisterService(&service);
std::unique_ptr<Server> server(builder.BuildAndStart());
```

`InsecureServerCredentials()` 表示明文通信，生产环境可换成 `SslServerCredentials`。

**第三步：阻塞等待**

```cpp
server->Wait();   // 主线程在此阻塞，直到服务器关闭
```

gRPC C++ 内部维护线程池处理并发请求，`Wait()` 本身不占用 CPU。

---

### 2.3 并发安全

`mission_counter_` 使用 `std::atomic<int32_t>`，gRPC 框架会用多线程并发调用同一个 `CppServiceImpl` 实例的方法，原子类型保证自增操作无数据竞争：

```cpp
int32_t id = ++mission_counter_;   // 原子前自增，线程安全
```

---

## 3. 接口一览

| RPC | 请求字段 | 响应字段 | 说明 |
|---|---|---|---|
| `Add` | `a: int32, b: int32` | `result: int32` | 整数加法 |
| `Multiply` | `a: int32, b: int32` | `result: int32` | 整数乘法 |
| `CreateMission` | `name: string` | `status: string, id: int32` | 创建任务，返回自增 ID |

错误处理：`name` 为空时 `id=-1`，`status` 返回错误描述，而不是抛出 gRPC 错误码——这是一种"业务错误走响应字段"的常见模式。

---

## 4. 构建流程

```bash
mkdir out && cd out
cmake ..
cmake --build .
```

构建步骤说明：
```
cmake ..
    └─ protoc 生成 service.pb.cc / service.grpc.pb.cc
cmake --build .
    └─ 编译 main.cpp + grpc_server.cpp + 生成代码
    └─ 链接 grpc++ + protobuf → cpp_service_server
```

启动：
```bash
./cpp_service_server               # 默认监听 0.0.0.0:50051
./cpp_service_server 0.0.0.0:50052 # 自定义地址
```

---

## 5. 扩展新 RPC 的步骤

1. 在 `proto/service.proto` 中添加新的 `message` 和 `rpc`
2. 重新 cmake build，自动重新生成代码
3. 在 `CppServiceImpl` 中 override 新方法
4. Python 侧重新生成 stub（`python -m grpc_tools.protoc ...`）或更新 `client/generated/`
