from client.base_client import BaseClient


class RpcClient(BaseClient):
    """C++服务RPC客户端"""

    def add(self, a: int, b: int) -> int:
        """调用C++加法服务"""
        result = self.get("/add", params={"a": a, "b": b})
        return result["result"]

    def create_mission(self, name: str) -> dict:
        """创建任务"""
        return self.post("/mission", json={"name": name})