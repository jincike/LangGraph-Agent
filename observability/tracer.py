from typing import Optional
from langsmith import Client
from config.settings import get_settings


def get_tracer():
    """获取LangSmith追踪器"""
    settings = get_settings()

    if not settings.LANGCHAIN_TRACING_V2:
        return None

    try:
        client = Client(api_key=settings.LANGCHAIN_API_KEY)
        return client
    except Exception as e:
        print(f"Failed to initialize LangSmith tracer: {e}")
        return None
