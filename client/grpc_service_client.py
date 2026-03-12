from client.service_client import AbstractServiceClient
from client.grpc_base_client import GrpcBaseClient
from client.generated import service_pb2


class GrpcServiceClient(AbstractServiceClient):
    """基于 gRPC 的实现（生产用）"""

    def __init__(self):
        self._grpc = GrpcBaseClient()

    def add(self, a: int, b: int) -> int:
        response = self._grpc.stub.Add(service_pb2.AddRequest(a=a, b=b))
        return response.result

    def multiply(self, a: int, b: int) -> int:
        response = self._grpc.stub.Multiply(service_pb2.MultiplyRequest(a=a, b=b))
        return response.result

    def create_mission(self, name: str) -> dict:
        response = self._grpc.stub.CreateMission(
            service_pb2.CreateMissionRequest(name=name)
        )
        return {"status": response.status, "id": response.id}
