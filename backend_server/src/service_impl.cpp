#include "service_impl.h"
#include <atomic>

// ─── Shared State ─────────────────────────────────────────────────────────────
// 任务计数器：gRPC 和 HTTP 两个协议共享同一个状态
// 使用 atomic 保证线程安全

static std::atomic<int32_t> mission_counter{0};

// ─── Business Logic ───────────────────────────────────────────────────────────

int32_t add_impl(int32_t a, int32_t b)
{
    return a + b;
}

int32_t multiply_impl(int32_t a, int32_t b)
{
    return a * b;
}

std::pair<std::string, int32_t> create_mission_impl(const std::string& name)
{
    if (name.empty()) {
        return {"error: mission name cannot be empty", -1};
    }
    int32_t id = ++mission_counter;
    return {"success", id};
}
