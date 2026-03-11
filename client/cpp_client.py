from client.base_client import BaseClient


class CppClient(BaseClient):
    """C++服务客户端"""

    def multiply(self, a: int, b: int) -> int:
        """调用C++乘法服务"""
        result = self.get("/multiply", params={"a": a, "b": b})
        return result["result"]