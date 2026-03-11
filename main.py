import sys
import uuid

from langchain_core.messages import HumanMessage
from agent.graph import graph
from observability.logger import setup_logging, get_logger

# 初始化日志
setup_logging()
logger = get_logger(__name__)

session_id = str(uuid.uuid4())
logger.info(f"Starting CLI session: {session_id}")

while True:
    try:
        q = input("请输入>>> ").strip()

        if not q:
            continue

        if q.lower() in ['exit', 'quit', 'q']:
            logger.info("Exiting CLI")
            break

        res = graph.invoke(
            {
                "messages": [HumanMessage(content=q)],
                "iteration_count": 0,
                "error_count": 0,
                "session_id": session_id
            },
            config={"configurable": {"thread_id": session_id}}
        )

        print(res["messages"][-1].content)

    except KeyboardInterrupt:
        logger.info("Interrupted by user")
        break
    except Exception as e:
        logger.error(f"Error: {e}")
        print(f"错误: {e}")