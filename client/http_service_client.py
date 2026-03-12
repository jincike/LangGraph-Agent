from client.service_client import AbstractServiceClient
from client.base_client import BaseClient


class HttpServiceClient(AbstractServiceClient):
    """基于 HTTP/REST 的实现（开发/调试用）"""

    def __init__(self):
        self._http = BaseClient()

    def add(self, a: int, b: int) -> int:
        result = self._http.get("/add", params={"a": a, "b": b})
        return result["result"]

    def multiply(self, a: int, b: int) -> int:
        result = self._http.get("/multiply", params={"a": a, "b": b})
        return result["result"]

    def create_mission(self, name: str) -> dict:
        return self._http.post("/mission", json={"name": name})
