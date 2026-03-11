import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Optional
from langchain_core.messages import HumanMessage
from agent.graph import graph
from observability.logger import setup_logging, get_logger
import uuid

setup_logging()
logger = get_logger(__name__)

app = FastAPI(title="LangGraph Agent API", version="1.0.0")


class AgentRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=5000)
    session_id: Optional[str] = None


class AgentResponse(BaseModel):
    response: str
    session_id: str


@app.post("/agent/invoke", response_model=AgentResponse)
async def invoke_agent(req: AgentRequest):
    """调用Agent处理用户消息"""
    session_id = req.session_id or str(uuid.uuid4())

    try:
        logger.info(f"Invoking agent for session: {session_id}")

        result = graph.invoke(
            {
                "messages": [HumanMessage(content=req.message)],
                "iteration_count": 0,
                "error_count": 0,
                "session_id": session_id
            },
            config={"configurable": {"thread_id": session_id}}
        )

        response_content = result["messages"][-1].content
        logger.info(f"Agent response: {response_content}")

        return AgentResponse(
            response=response_content,
            session_id=session_id
        )

    except Exception as e:
        logger.error(f"Error invoking agent: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")


@app.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
