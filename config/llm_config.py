from langchain_openai import ChatOpenAI

def get_llm():
#---------------------
#初始化LLM
#--------------------
    return ChatOpenAI(
        # model="gpt-4o-mini",
        # temperature=0

        # 使用dp
        #model="deepseek-chat",
        #base_url="https://api.deepseek.com",
        #api_key="sk-3493b7f9f140446d8025c6279dc744a0"

        #自建VLLM
        model="Qwen3-14B-AWQ",
        api_key="EMPTY",
        base_url="http://192.168.1.80:9000/v1",
        temperature=0.6,
        streaming=False,
        max_tokens=512,
        model_kwargs={
            "tool_choice": "auto"
        }
        # ollama

    )