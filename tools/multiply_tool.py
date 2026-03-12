from observability.logger import get_logger
from tools.registry import register_tool
from client.service_client import ServiceClient

logger = get_logger(__name__)
client = ServiceClient()


@register_tool
def multiply_fun(a: int, b: int) -> int:
    """调用 C++ 后端服务计算两个整数的乘积。

    适用场景：用户明确要求将两个整数相乘，且需要通过后端服务执行时使用。
    与 calculator 的区别：本工具直接接受两个独立的整数参数，由 C++ 服务完成计算，
    适合需要验证后端服务调用的场景。
    输入格式：两个独立的整数 a 和 b，例如 a=3, b=6。
    返回值：直接返回纯数字结果，不要汉字，不要放在box或者括号之内。
    """
    logger.info(f"multiply_fun tool is called, with a={a}, b={b}")
    return client.multiply(a, b)
