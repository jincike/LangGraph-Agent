from agent.graph import graph

while True:

    q=input(">>> ")

    res=graph.invoke({"input":q})

    print(res["result"])