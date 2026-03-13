from observability.logger import get_logger
from tools.registry import register_tool
from functools import lru_cache
from tools.validation import coerce_int32

logger = get_logger(__name__)


@lru_cache(maxsize=1)
def _get_client():
    """Lazy init client to avoid import-time hard dependency on gRPC stubs."""
    from client.service_client import ServiceClient
    return ServiceClient()


@register_tool(category="backend", version="1.0")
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
        left = coerce_int32(a, field_name="a")
        right = coerce_int32(b, field_name="b")
        logger.info("multiply_fun tool called, a=%s, b=%s", left, right)
        result = _get_client().multiply(left, right)
        logger.info("multiply_fun tool success, result=%s", result)
        return result
    except Exception as e:
        logger.error("multiply_fun tool error: %s", e)
        raise    # 让错误可见，不要被 LLM 静默 fallback
   
