#include <string>
#include <crow.h>
#include "service_impl.h"

// ─── HTTP Protocol Adapter ────────────────────────────────────────────────────
// 协议适配层：处理 HTTP 请求，调用业务逻辑层函数
// 职责：JSON 解析/生成、参数验证、HTTP 状态码处理

int crow_http_main(int port)
{
    crow::SimpleApp app;

    // GET /add?a=X&b=Y  →  {"result": X+Y}
    CROW_ROUTE(app, "/add")
    ([](const crow::request& req) {
        auto pa = req.url_params.get("a");
        auto pb = req.url_params.get("b");
        if (!pa || !pb) {
            crow::json::wvalue err;
            err["error"] = "missing required parameters: a, b";
            return crow::response(400, err);
        }
        crow::json::wvalue res;
        res["result"] = add_impl(std::stoi(pa), std::stoi(pb));
        return crow::response(res);
    });

    // GET /multiply?a=X&b=Y  →  {"result": X*Y}
    CROW_ROUTE(app, "/multiply")
    ([](const crow::request& req) {
        auto pa = req.url_params.get("a");
        auto pb = req.url_params.get("b");
        if (!pa || !pb) {
            crow::json::wvalue err;
            err["error"] = "missing required parameters: a, b";
            return crow::response(400, err);
        }
        crow::json::wvalue res;
        res["result"] = multiply_impl(std::stoi(pa), std::stoi(pb));
        return crow::response(res);
    });

    // POST /mission  body: {"name":"..."}  →  {"status":"success","id":N}
    CROW_ROUTE(app, "/mission").methods(crow::HTTPMethod::POST)
    ([](const crow::request& req) {
        crow::json::wvalue res;
        auto body = crow::json::load(req.body);
        if (!body || !body.has("name")) {
            res["status"] = "error: mission name cannot be empty";
            res["id"]     = -1;
            return crow::response(400, res);
        }
        auto [status, id] = create_mission_impl(std::string(body["name"].s()));
        res["status"] = status;
        res["id"]     = id;
        return crow::response(res);
    });

    // Use a fixed worker pool size to avoid over-consuming CPU on smaller boxes.
    // Crow's multithreaded() defaults to std::thread::hardware_concurrency().
    app.port(port).concurrency(8).run();
    return 0;
}
