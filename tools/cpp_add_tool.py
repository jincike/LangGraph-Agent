from client.rpc_client import CppClient
from tools.registry import register_tool

client=CppClient()

@register_tool
def calculator(expr: str) -> str:
    """计算表达式"""
    print("calculator tool is called")
    return str(eval(expr))