from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache
from typing import Optional


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", case_sensitive=True)

    # LLM配置
    LLM_MODEL: str = "Qwen3-14B-AWQ"
    LLM_BASE_URL: str = "http://192.168.1.80:9000/v1"
    LLM_API_KEY: str = "EMPTY"
    LLM_TEMPERATURE: float = 0.6
    LLM_MAX_TOKENS: int = 512

    # C++服务配置
    USE_GRPC: bool = True                            # True=gRPC, False=HTTP
    CPP_GRPC_ADDRESS: str = "localhost:50051"        # gRPC 地址
    CPP_SERVICE_URL: str = "http://localhost:9001"   # HTTP 地址（备用）
    CPP_SERVICE_TIMEOUT: int = 30

    # 日志配置
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"

    # LangSmith配置
    LANGCHAIN_TRACING_V2: bool = False
    LANGCHAIN_API_KEY: Optional[str] = None
    LANGCHAIN_PROJECT: str = "langgraph-cpp-agent"


@lru_cache()
def get_settings() -> Settings:
    return Settings()
