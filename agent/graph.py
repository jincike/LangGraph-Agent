from langgraph.graph import StateGraph,END
from typing import TypedDict

from tools.cpp_tool import cpp_add

class AgentState(TypedDict):

    input:str
    result:str


def agent_node(state):

    text=state["input"]

    if "加" in text:

        res=cpp_add.invoke({"a":1,"b":2})

        return {"result":f"计算结果:{res}"}

    return {"result":"没有调用工具"}


builder=StateGraph(AgentState)

builder.add_node("agent",agent_node)

builder.set_entry_point("agent")

builder.add_edge("agent",END)

graph=builder.compile()