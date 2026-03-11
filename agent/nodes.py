from config.llm_config import get_llm
from tools.registry import TOOLS
from observability.logger import get_logger

logger = get_logger(__name__)
llm = get_llm()
llm_with_tools = llm.bind_tools(TOOLS, tool_choice="auto")


def agent_node(state):
    """Agent节点：调用LLM生成响应"""
    messages = state["messages"]
    iteration_count = state.get("iteration_count", 0)

    logger.info(f"Agent node called, iteration: {iteration_count}")

    try:
        response = llm_with_tools.invoke(messages)
        return {
            "messages": [response],
            "iteration_count": iteration_count + 1
        }
    except Exception as e:
        logger.error(f"Agent node error: {e}")
        from langchain_core.messages import AIMessage
        error_count = state.get("error_count", 0)
        return {
            "messages": [AIMessage(content=f"处理出错: {str(e)}")],
            "error_count": error_count + 1
        }


def error_handler_node(state):
    """错误处理节点"""
    logger.warning("Error handler triggered")
    from langchain_core.messages import AIMessage
    return {
        "messages": [AIMessage(content="抱歉，处理请求时出现错误，请稍后重试。")]
    }