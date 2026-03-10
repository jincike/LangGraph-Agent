from langchain_core.messages import HumanMessage
from config.llm_config import get_llm
from tools.registry import TOOLS
import json
from langchain_core.messages import messages_to_dict
import tools.cpp_add_tool

llm=get_llm()

llm_with_tools=llm.bind_tools(TOOLS,tool_choice="auto")

def agent_node(state):

    messages=state["messages"]
    print(messages)
    for msg in messages:
        print(f"role: {msg.type}, content: {msg.content}, tool_calls: {getattr(msg, 'tool_calls', None)}")
    response=llm_with_tools.invoke(messages)
    print(json.dumps(messages_to_dict(messages),indent=2,ensure_ascii=False))
    #response=llm.invoke("1+3等于多少")
    return {"messages":[response]}