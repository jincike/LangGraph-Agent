#include <iostream>
#include <memory>
#include <string>

#include <grpcpp/grpcpp.h>
#include "service.grpc.pb.h"
#include "service_impl.h"

using grpc::Server;
using grpc::ServerBuilder;
using grpc::ServerContext;
using grpc::Status;

using cpp_service::CppService;
using cpp_service::AddRequest;
using cpp_service::AddResponse;
using cpp_service::MultiplyRequest;
using cpp_service::MultiplyResponse;
using cpp_service::CreateMissionRequest;
using cpp_service::CreateMissionResponse;

// ─── gRPC Protocol Adapter ────────────────────────────────────────────────────
// 协议适配层：处理 gRPC 请求，调用业务逻辑层函数
// 职责：Protobuf 序列化/反序列化、参数转换、结果封装

class CppServiceImpl final : public CppService::Service {
public:
    Status Add(ServerContext* context,
               const AddRequest* request,
               AddResponse* response) override
    {
        int32_t result = add_impl(request->a(), request->b());
        response->set_result(result);
        std::cout << "[Add] " << request->a() << " + " << request->b()
                  << " = " << result << std::endl;
        return Status::OK;
    }

    Status Multiply(ServerContext* context,
                    const MultiplyRequest* request,
                    MultiplyResponse* response) override
    {
        int32_t result = multiply_impl(request->a(), request->b());
        response->set_result(result);
        std::cout << "[Multiply] " << request->a() << " * " << request->b()
                  << " = " << result << std::endl;
        return Status::OK;
    }

    Status CreateMission(ServerContext* context,
                         const CreateMissionRequest* request,
                         CreateMissionResponse* response) override
    {
        auto [status, id] = create_mission_impl(request->name());
        response->set_status(status);
        response->set_id(id);
        std::cout << "[CreateMission] name=" << request->name()
                  << " status=" << status << " id=" << id << std::endl;
        return Status::OK;
    }
};

// ─── Main ─────────────────────────────────────────────────────────────────────

void RunServer(const std::string& address) {
    CppServiceImpl service;

    ServerBuilder builder;
    builder.AddListeningPort(address, grpc::InsecureServerCredentials());
    builder.RegisterService(&service);

    std::unique_ptr<Server> server(builder.BuildAndStart());
    std::cout << "CppService gRPC server listening on " << address << std::endl;
    server->Wait();
}

int grpc_main(int argc, char** argv) {
    std::string address = "0.0.0.0:50051";
    if (argc > 1) {
        address = argv[1];
    }
    RunServer(address);
    return 0;
}
