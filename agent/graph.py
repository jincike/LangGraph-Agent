from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langgraph.checkpoint.memory import MemorySaver

from agent.nodes import agent_node, error_handler_node
from agent.state import AgentState
from tools.registry import TOOLS
from observability.logger import get_logger

logger = get_logger(__name__)

tool_node = ToolNode(TOOLS)
MAX_ITERATIONS = 5


def should_continue(state):
    """路由逻辑：决定下一步"""
    messages = state["messages"]
    iteration_count = state.get("iteration_count", 0)
    error_count = state.get("error_count", 0)

    # 错误处理
    if error_count > 2:
        logger.error("Too many errors, stopping")
        return "error"

    # 防止无限循环
    if iteration_count >= MAX_ITERATIONS:
        logger.warning("Max iterations reached")
        return "end"

    if not messages:
        return "end"

    last = messages[-1]
    if hasattr(last, "tool_calls") and last.tool_calls:
        return "tools"

    return "end"


def create_graph():
    """创建并编译图"""
    builder = StateGraph(AgentState)

    # 添加节点
    builder.add_node("agent", agent_node)
    builder.add_node("tools", tool_node)
    builder.add_node("error_handler", error_handler_node)

    # 设置入口
    builder.set_entry_point("agent")

    # 条件路由
    builder.add_conditional_edges(
        "agent",
        should_continue,
        {
            "tools": "tools",
            "error": "error_handler",
            "end": END
        }
    )

    # 工具执行后返回agent（支持多轮）
    builder.add_edge("tools", "agent")
    builder.add_edge("error_handler", END)

    # 添加检查点支持
    memory = MemorySaver()
    return builder.compile(checkpointer=memory)


graph = create_graph()
