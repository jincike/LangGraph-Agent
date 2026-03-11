from observability.logger import get_logger
from tools.registry import register_tool
from client.cpp_client import CppClient

logger = get_logger(__name__)
client = CppClient()


@register_tool
def multiply_fun(a: int, b: int) -> int:
    """计算两个数字相乘"""
    logger.info(f"multiply_fun tool is called, with a={a}, b={b}")
    return client.multiply(a, b)
