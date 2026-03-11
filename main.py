import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stdin = io.TextIOWrapper(sys.stdin.buffer, encoding='utf-8')

from langchain_core.messages import HumanMessage
from agent.graph import graph

while True:

    #q=input("请输入(Utf-8)>>> ")
    print("请输入>>> ", end="", flush=True)
    q = sys.stdin.readline().strip()

    res=graph.invoke({
        "messages":[HumanMessage(content=q)]
    })

    print(res["messages"][-1].content)