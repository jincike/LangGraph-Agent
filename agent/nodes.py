from config.llm_config import get_llm
from tools.registry import TOOLS

llm=get_llm()

llm_with_tools=llm.bind_tools(TOOLS,tool_choice="auto")

def agent_node(state):

    messages=state["messages"]
    
    response=llm_with_tools.invoke(messages)
    #print(json.dumps(messages_to_dict(messages),indent=2,ensure_ascii=False))
    #response=llm.invoke("1+3等于多少")
    return {"messages":[response]}