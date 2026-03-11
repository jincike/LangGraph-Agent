from typing import Annotated, Sequence
from typing_extensions import TypedDict
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages


class AgentState(TypedDict):
    """Agent状态，包含消息历史和元数据"""
    messages: Annotated[Sequence[BaseMessage], add_messages]
    iteration_count: int
    error_count: int
    session_id: str