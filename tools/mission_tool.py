from client.service_client import ServiceClient
from tools.registry import register_tool
from observability.logger import get_logger

logger = get_logger(__name__)
client = ServiceClient()


@register_tool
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
        logger.info(f"create_mission tool is called, with name={name}")
        res = client.create_mission(name)
        logger.info(f"create_mission tool success, status={res.get('status')}, id={res.get('id')}")
        return res.get("status", "unknown")
    except Exception as e:
        logger.error(f"create_mission tool error: {e}")
        raise
