#include <iostream>
#include <memory>
#include <string>
#include <atomic>

#include <grpcpp/grpcpp.h>
#include "service.grpc.pb.h"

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

// ─── Service Implementation ───────────────────────────────────────────────────

class CppServiceImpl final : public CppService::Service {
public:
    CppServiceImpl() : mission_counter_(0) {}

    // 加法
    Status Add(ServerContext* context,
               const AddRequest* request,
               AddResponse* response) override
    {
        int32_t result = request->a() + request->b();
        response->set_result(result);
        std::cout << "[Add] " << request->a() << " + " << request->b()
                  << " = " << result << std::endl;
        return Status::OK;
    }

    // 乘法
    Status Multiply(ServerContext* context,
                    const MultiplyRequest* request,
                    MultiplyResponse* response) override
    {
        int32_t result = request->a() * request->b();
        response->set_result(result);
        std::cout << "[Multiply] " << request->a() << " * " << request->b()
                  << " = " << result << std::endl;
        return Status::OK;
    }

    // 创建任务
    Status CreateMission(ServerContext* context,
                         const CreateMissionRequest* request,
                         CreateMissionResponse* response) override
    {
        if (request->name().empty()) {
            response->set_status("error: mission name cannot be empty");
            response->set_id(-1);
            return Status::OK;
        }

        int32_t id = ++mission_counter_;
        response->set_status("success");
        response->set_id(id);
        std::cout << "[CreateMission] name=" << request->name()
                  << " id=" << id << std::endl;
        return Status::OK;
    }

private:
    std::atomic<int32_t> mission_counter_;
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
