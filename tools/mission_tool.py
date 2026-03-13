from client.service_client import ServiceClient
from tools.registry import register_tool
from observability.logger import get_logger

logger = get_logger(__name__)
client = ServiceClient()


@register_tool
def create_mission(name: str) -> str:
    """在后端系统中创建一个新任务（Mission）。

    适用场景：用户要求创建任务、新建任务、添加任务时使用。
    输入格式：任务名称字符串，例如 "数据备份任务"、"每日巡检"。
    """
    try:
        logger.info(f"create_mission tool is called, with name={name}")
        res = client.create_mission(name)
        logger.info(f"create_mission tool success, status={res.get('status')}, id={res.get('id')}")
        return res.get("status", "unknown")
    except Exception as e:
        logger.error(f"create_mission tool error: {e}")
        raise
