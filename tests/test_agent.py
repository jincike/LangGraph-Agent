import os
import pytest
from langchain_core.messages import HumanMessage
from agent.graph import graph

CONFIG = {"configurable": {"thread_id": "test-session"}}
pytestmark = pytest.mark.skipif(
    os.getenv("RUN_INTEGRATION_TESTS") != "1",
    reason="Set RUN_INTEGRATION_TESTS=1 to run integration tests.",
)


def test_multiply_tool():
    """测试乘法工具"""
    result = graph.invoke({
        "messages": [HumanMessage(content="计算3*6")],
        "iteration_count": 0,
        "error_count": 0,
        "session_id": "test-session"
    }, config=CONFIG)

    response = result["messages"][-1].content
    assert "18" in response


def test_calculator_tool():
    """测试计算器工具"""
    result = graph.invoke({
        "messages": [HumanMessage(content="计算10+5")],
        "iteration_count": 0,
        "error_count": 0,
        "session_id": "test-session"
    }, config=CONFIG)

    response = result["messages"][-1].content
    assert "15" in response or "15.0" in response
