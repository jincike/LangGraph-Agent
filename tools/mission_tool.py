from client.service_client import ServiceClient
from tools.registry import register_tool

client = ServiceClient()


@register_tool
def create_mission(name: str) -> str:
    """在后端系统中创建一个新任务（Mission）。

    适用场景：用户要求创建任务、新建任务、添加任务时使用。
    输入格式：任务名称字符串，例如 "数据备份任务"、"每日巡检"。
    """
    res = client.create_mission(name)
    return res.get("status", "unknown")
