cmake_minimum_required(VERSION 3.16)
project(CppServiceServer)

set(CMAKE_CXX_STANDARD 17)

# ─── 查找依赖 ─────────────────────────────────────────────────────────────────
find_package(Threads REQUIRED)
find_package(Protobuf REQUIRED)
find_package(gRPC CONFIG REQUIRED)   # vcpkg 或系统安装

# ─── Crow（header-only）────────────────────────────────────────────────────────
# 优先使用本地缓存（third_party/crow），离线环境无需网络
set(CROW_LOCAL_PATH "${CMAKE_CURRENT_SOURCE_DIR}/third_party/crow")
if(EXISTS "${CROW_LOCAL_PATH}/CMakeLists.txt")
    add_subdirectory("${CROW_LOCAL_PATH}" crow_build EXCLUDE_FROM_ALL)
else()
    # 本地不存在时从 GitHub 下载
    include(FetchContent)
    FetchContent_Declare(
        Crow
        GIT_REPOSITORY https://github.com/CrowCpp/Crow.git
        GIT_TAG        v1.2.0
    )
    FetchContent_MakeAvailable(Crow)
endif()

# ─── 生成 protobuf / grpc 代码 ────────────────────────────────────────────────
set(PROTO_FILE "${CMAKE_CURRENT_SOURCE_DIR}/proto/service.proto")
set(PROTO_OUT  "${CMAKE_CURRENT_BINARY_DIR}")

# protobuf 生成
get_filename_component(PROTO_ABS "${PROTO_FILE}" ABSOLUTE)
get_filename_component(PROTO_DIR "${PROTO_ABS}" PATH)

add_custom_command(
    OUTPUT
        "${PROTO_OUT}/service.pb.cc"
        "${PROTO_OUT}/service.pb.h"
        "${PROTO_OUT}/service.grpc.pb.cc"
        "${PROTO_OUT}/service.grpc.pb.h"
    COMMAND protobuf::protoc
        "--proto_path=${PROTO_DIR}"
        "--cpp_out=${PROTO_OUT}"
        "--grpc_out=${PROTO_OUT}"
        "--plugin=protoc-gen-grpc=$<TARGET_FILE:gRPC::grpc_cpp_plugin>"
        "${PROTO_ABS}"
    DEPENDS "${PROTO_ABS}"
    COMMENT "Generating protobuf/gRPC sources from service.proto"
)

add_library(service_proto STATIC
    "${PROTO_OUT}/service.pb.cc"
    "${PROTO_OUT}/service.grpc.pb.cc"
)
target_include_directories(service_proto PUBLIC "${PROTO_OUT}")
target_link_libraries(service_proto PUBLIC
    protobuf::libprotobuf
    gRPC::grpc++
)

# ─── 可执行文件 ───────────────────────────────────────────────────────────────
add_executable(cpp_service_server
        main.cpp
        src/service_impl.cpp
        src/grpc_server.cpp
        src/crow_server.cpp)
target_link_libraries(cpp_service_server PRIVATE
    service_proto
    Threads::Threads
    Crow::Crow
)
