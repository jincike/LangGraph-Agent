from langgraph.graph import StateGraph,END
from langgraph.prebuilt import ToolNode

from agent.nodes import agent_node
from agent.state import AgentState
from tools.registry import TOOLS

tool_node=ToolNode(TOOLS)

builder=StateGraph(AgentState)

def should_continue(state):
    messages = state["messages"]
    last = messages[-1]
    if last.tool_calls:
        return "tools"
    return "end"

builder.add_node("agent",agent_node)
builder.add_node("tools",tool_node)

builder.set_entry_point("agent")
builder.add_conditional_edges(
    "agent",
    should_continue,
    {
        "tools": "tools",
        "end": END
    }
)

#仅调用一次，不要循环调用
#builder.add_edge("tools","agent")
builder.add_edge("tools", END)

graph=builder.compile()