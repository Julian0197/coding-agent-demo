import os
from dotenv import load_dotenv

from langchain_openai import ChatOpenAI

# 加载 .env 文件中的环境变量
load_dotenv()

def init_chat_model():
    return ChatOpenAI(
        model="doubao-seed-1.6",
        temperature=0,
        api_key=os.getenv("ARK_API_KEY"),
        max_tokens=8 * 1024,
        extra_body={
            "thinking": {
                "type": "disabled"  # 如果需要推理，这里可以设置为 "auto"
            }
        },
    )