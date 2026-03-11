from tools.registry import register_tool
from client.cpp_client import CppClient

client=CppClient()

@register_tool
def multiply_fun(a:int,b:int)->int:
    """计算两个数字相乘"""
    print("multiply_fun tool is called")
    return client.multiply(a,b)