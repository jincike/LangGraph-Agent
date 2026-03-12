"""
gRPC 基础客户端。

使用前需先生成 protobuf 桩代码：
    cd LangGraph_demo
    python scripts/generate_proto.py
"""
import logging
from typing import Optional

import grpc
from client.generated import service_pb2, service_pb2_grpc
from config.settings import get_settings


class GrpcBaseClient:
    """gRPC 基础客户端，管理 channel 和 stub 生命周期"""

    def __init__(self, address: Optional[str] = None):
        settings = get_settings()
        self.address = address or settings.CPP_GRPC_ADDRESS
        self.logger = logging.getLogger(self.__class__.__name__)

        self.channel = grpc.insecure_channel(self.address)
        self.stub = service_pb2_grpc.CppServiceStub(self.channel)
        self.logger.info(f"gRPC channel created: {self.address}")

    def close(self):
        self.channel.close()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()
