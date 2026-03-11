from client.rpc_client import RpcClient
from tools.registry import register_tool

client = RpcClient()


@register_tool
def create_mission(name: str) -> str:
    """创建任务"""
    res = client.create_mission(name)
    return res.get("status", "unknown")
