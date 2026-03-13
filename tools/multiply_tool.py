from observability.logger import get_logger
from tools.registry import register_tool
from client.service_client import ServiceClient

logger = get_logger(__name__)
client = ServiceClient()


@register_tool
def multiply_fun(a: int, b: int) -> int:
    """
    Multiply two integers using C++ backend service.
    Use this when you need to calculate the product of two numbers via backend.

    Args:
        a: First integer
        b: Second integer

    Returns:
        Product of a and b

    Example: multiply_fun(3, 4) returns 12
    """
    try:
        logger.info(f"multiply_fun tool is called, with a={a}, b={b}")
        result = client.multiply(a,b)
        logger.info(f"multiply_fun tool is called success, with result={result}")
        return result
    except Exception as e:
        logger.error(f"multiply_fun tool error: {e}")
        raise    # 让错误可见，不要被 LLM 静默 fallback
   
