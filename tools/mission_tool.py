from langchain.tools import tool
from client.rpc_client import CppClient
from tools.registry import register_tool

client=CppClient()

@register_tool
@tool
def create_mission(name:str)->str:
    """创建任务"""

    res=client.create_mission(name)

    return res["status"]