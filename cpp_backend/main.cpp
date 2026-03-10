#include <crow.h>

crow::json::wvalue create_mission(std::string name)
{
    crow::json::wvalue res;
    res["status"] = "ok";
    res["mission"] = name;
    return res;
}

int main()
{
    crow::SimpleApp app;

    CROW_ROUTE(app,"/mission/create")
    ([](const crow::request& req){

        auto name=req.url_params.get("name");

        return create_mission(name);
    });

    app.port(9000).multithreaded().run();
}