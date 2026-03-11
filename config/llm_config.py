from langchain_openai import ChatOpenAI
from config.settings import get_settings


def get_llm():
    """初始化LLM，使用配置文件"""
    settings = get_settings()

    return ChatOpenAI(
        model=settings.LLM_MODEL,
        api_key=settings.LLM_API_KEY,
        base_url=settings.LLM_BASE_URL,
        temperature=settings.LLM_TEMPERATURE,
        streaming=False,
        max_tokens=settings.LLM_MAX_TOKENS,
        model_kwargs={"tool_choice": "auto"}
    )