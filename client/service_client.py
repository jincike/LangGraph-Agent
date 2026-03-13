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

logger = logging.getLogger(__name__)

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

def _create_grpc_client() -> AbstractServiceClient:
    """创建 gRPC 客户端（延迟导入，避免硬依赖）"""
    from client.grpc_service_client import GrpcServiceClient
    return GrpcServiceClient()


def _create_http_client() -> AbstractServiceClient:
    """创建 HTTP 客户端"""
    from client.http_service_client import HttpServiceClient
    return HttpServiceClient()


def ServiceClient() -> AbstractServiceClient:
    """根据配置返回对应的客户端实例（USE_GRPC=true → gRPC，false → HTTP）"""
    if get_settings().USE_GRPC:
        try:
            logger.debug("ServiceClient: using gRPC")
            return _create_grpc_client()
        except (ImportError, ModuleNotFoundError) as exc:
            logger.warning(
                "ServiceClient: gRPC unavailable, fallback to HTTP. reason=%s",
                exc,
            )
    logger.debug("ServiceClient: using HTTP")
    return _create_http_client()
