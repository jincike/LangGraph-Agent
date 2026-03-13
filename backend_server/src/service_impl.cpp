#include "service_impl.h"
#include <atomic>
#include <iostream>

// ─── Shared State ─────────────────────────────────────────────────────────────
// 任务计数器：gRPC 和 HTTP 两个协议共享同一个状态
// 使用 atomic 保证线程安全

static std::atomic<int32_t> mission_counter{0};

// ─── Business Logic ───────────────────────────────────────────────────────────

int32_t add_impl(int32_t a, int32_t b)
{
    int32_t result = a + b;
    std::cout << "backend_server : add_impl is called, result ：" << result << std::endl;
    return result;
}

int32_t multiply_impl(int32_t a, int32_t b)
{
    int32_t result = a * b;
    std::cout << "backend_server : multiply_impl is called, result ：" << result << std::endl;
    return result;
}

std::pair<std::string, int32_t> create_mission_impl(const std::string& name)
{
    if (name.empty()) {
        return {"error: mission name cannot be empty", -1};
    }
    int32_t id = ++mission_counter;
    return {"success", id};
}
