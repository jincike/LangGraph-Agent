# from langchain_openai import ChatOpenAI
#
# llm = ChatOpenAI(
#     model="Qwen3-14B-AWQ",
#     api_key="EMPTY",
#     base_url="http://192.168.1.80:9000/v1",
#     temperature=0.6,
#     streaming=True,
#     max_tokens=512,
# )
#
# print(llm.invoke("你好"))

from openai import OpenAI

client = OpenAI(base_url="http://192.168.1.80:9000/v1", api_key="EMPTY")
response = client.chat.completions.create(
    model="Qwen3-14B-AWQ",
    messages=[{"role": "user", "content": "1+3"}],
    tools=[{
        "type": "function",
        "function": {
            "name": "calculator",
            "description": "计算",
            "parameters": {
                "type": "object",
                "properties": {
                    "expr": {"type": "string"}
                }
            }
        }
    }],
    tool_choice="auto",
    temperature=0.6,
    max_tokens=512
)
print(response)