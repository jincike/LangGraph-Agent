from langchain.tools import tool
from client.cpp_client import CppClient

client=CppClient()

@tool
def cpp_add(a:int,b:int)->int:
    """调用C++接口进行加法计算"""

    return client.add(a,b)