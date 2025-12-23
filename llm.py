import os
import openai
from dotenv import load_dotenv

load_dotenv()

openai.api_key = os.getenv("OPENAI_API_KEY")

async def stream_llm(messages, websocket):
    response = openai.ChatCompletion.create(
        model="gpt-4o-mini",
        messages=messages,
        stream=True
    )

    full_response = ""

    for chunk in response:
        delta = chunk.choices[0].delta
        if "content" in delta:
            token = delta["content"]
            full_response += token
            await websocket.send_text(token)

    return full_response
