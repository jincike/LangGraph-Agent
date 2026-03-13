#pragma once
#include <string>
#include <utility>

// ─── Business Logic Layer ─────────────────────────────────────────────────────
// 业务逻辑层：实现核心算法，与通信协议无关
// 可被 gRPC 和 HTTP 两种协议复用

// 整数加法
int32_t add_impl(int32_t a, int32_t b);

// 整数乘法
int32_t multiply_impl(int32_t a, int32_t b);

// 创建任务
// 返回: {status, mission_id}，如果 name 为空则返回错误状态
std::pair<std::string, int32_t> create_mission_impl(const std::string& name);
