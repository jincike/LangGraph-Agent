#include <string>
#include <thread>

// Forward declarations
int grpc_main(int argc, char** argv);   // defined in src/grpc_server.cpp
int crow_http_main(int port);           // defined in src/crow_server.cpp

int main(int argc, char** argv)
{
    int http_port = 9001;
    if (argc > 2) http_port = std::stoi(argv[2]);

    // gRPC runs in a background thread (blocks on server->Wait())
    std::thread grpc_thread([&]{ grpc_main(argc, argv); });

    // Crow runs on the main thread
    crow_http_main(http_port);

    grpc_thread.join();
    return 0;
}
