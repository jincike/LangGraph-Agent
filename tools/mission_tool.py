from tools.registry import register_tool
from observability.logger import get_logger
from functools import lru_cache
from tools.validation import require_non_empty_text

logger = get_logger(__name__)


@lru_cache(maxsize=1)
def _get_client():
    """Lazy init client to avoid import-time hard dependency on gRPC stubs."""
    from client.service_client import ServiceClient
    return ServiceClient()


@register_tool(category="backend", version="1.0")
def create_mission(name: str) -> str:
    """
    Create a new mission in the backend system.
    Use this when user wants to create, add, or start a new task/mission.

    Args:
        name: Mission name (e.g., "Daily Backup", "System Check")

    Returns:
        Mission creation status

    Example: create_mission("Daily Backup") returns "success"
    """
    try:
        normalized_name = require_non_empty_text(name, field_name="name", max_length=128)
        logger.info("create_mission tool called, name=%s", normalized_name)
        res = _get_client().create_mission(normalized_name)
        logger.info("create_mission tool success, status=%s, id=%s", res.get("status"), res.get("id"))
        return res.get("status", "unknown")
    except Exception as e:
        logger.error("create_mission tool error: %s", e)
        raise
