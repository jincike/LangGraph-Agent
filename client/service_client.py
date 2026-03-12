"""
C++ 后端服务客户端入口。

使用方式：
    from client.service_client import ServiceClient
    client = ServiceClient()
    client.add(1, 2)
    client.multiply(3, 4)
    client.create_mission("巡检任务")

切换通信协议：在 .env 中设置 USE_GRPC=true/false
"""
from abc import ABC, abstractmethod
import logging

from config.settings import get_settings


# ─── 抽象接口 ─────────────────────────────────────────────────────────────────

class AbstractServiceClient(ABC):
    """C++ 后端服务的业务接口"""

    @abstractmethod
    def add(self, a: int, b: int) -> int:
        """加法"""

    @abstractmethod
    def multiply(self, a: int, b: int) -> int:
        """乘法"""

    @abstractmethod
    def create_mission(self, name: str) -> dict:
        """创建任务，返回 {"status": ..., "id": ...}"""


# ─── 工厂函数 ─────────────────────────────────────────────────────────────────

def ServiceClient() -> AbstractServiceClient:
    """根据配置返回对应的客户端实例（USE_GRPC=true → gRPC，false → HTTP）"""
    if get_settings().USE_GRPC:
        from client.grpc_service_client import GrpcServiceClient
        logging.getLogger(__name__).debug("ServiceClient: using gRPC")
        return GrpcServiceClient()
    from client.http_service_client import HttpServiceClient
    logging.getLogger(__name__).debug("ServiceClient: using HTTP")
    return HttpServiceClient()
