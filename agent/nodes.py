from langchain_core.messages import AIMessage, SystemMessage

from config.llm_config import get_llm
from tools.registry import TOOLS
from observability.logger import get_logger

logger = get_logger(__name__)
llm = get_llm()
llm_with_tools = llm.bind_tools(TOOLS, tool_choice="auto")

SYSTEM_PROMPT = SystemMessage(content=(
    "You are a concise assistant. "
    "When a tool returns a result, reply with ONLY the bare result value — "
    "no explanation, no units, no punctuation, no Chinese characters."
))


def agent_node(state):
    """Agent节点：调用LLM生成响应"""
    messages = state["messages"]
    if not messages or not isinstance(messages[0], SystemMessage):
        messages = [SYSTEM_PROMPT] + list(messages)
    iteration_count = state.get("iteration_count", 0)

    logger.info(f"Agent node called, iteration: {iteration_count}")

    try:
        response = llm_with_tools.invoke(messages)
        logger.info(f"Agent node response, iteration: {iteration_count}")
        return {
            "messages": [response],
            "iteration_count": iteration_count + 1
        }
    except Exception as e:
        logger.error(f"Agent node error: {e}")
        error_count = state.get("error_count", 0)
        return {
            "messages": [AIMessage(content=f"Error: {str(e)}")],
            "error_count": error_count + 1
        }


def error_handler_node(state):
    """错误处理节点"""
    logger.warning("Error handler triggered")
    return {
        "messages": [AIMessage(content="An error occurred. Please try again.")]
    }
