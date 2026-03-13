from langchain_core.messages import AIMessage, SystemMessage

from config.llm_config import get_llm
from tools import load_builtin_tools
from tools.registry import TOOLS
from observability.logger import get_logger

logger = get_logger(__name__)
llm = get_llm()
# Ensure tools are registered before binding to the LLM.
load_builtin_tools()
llm_with_tools = llm.bind_tools(TOOLS, tool_choice="auto") #传入tool的“说明书”，工具执行还是在当前本地

SYSTEM_PROMPT = SystemMessage(content=(
    "You are an efficient assistant. Follow these rules:\n"
    "1. Analyze the request and identify ALL tools needed upfront\n"
    "2. Call multiple tools in parallel when they don't depend on each other\n"
    "3. Plan ahead: if tool B needs data from tool A, call A first\n"
    "4. When tools return results, reply with ONLY the bare result value\n"
    "5. No explanations, units, punctuation, or Chinese characters in final output"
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
