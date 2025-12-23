import uuid
import time
import openai
from fastapi import FastAPI, WebSocket
from dotenv import load_dotenv

from database import (
    create_session,
    log_event,
    fetch_events,
    finalize_session
)
from llm import stream_llm




load_dotenv()

app = FastAPI()

@app.websocket("/ws/session/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: str):
    await websocket.accept()

    session_id = str(uuid.uuid4())
    start_time = time.time()

    create_session(session_id, user_id)

    messages = [
        {"role": "system", "content": "You are a helpful AI assistant."}
    ]

    try:
        while True:
            user_message = await websocket.receive_text()

            messages.append({"role": "user", "content": user_message})
            log_event(session_id, "user", user_message)

            ai_message = await stream_llm(messages, websocket)

            messages.append({"role": "assistant", "content": ai_message})
            log_event(session_id, "assistant", ai_message)

    except Exception:
        duration = int(time.time() - start_time)

        events = fetch_events(session_id)

        summary_prompt = [
            {"role": "system", "content": "Summarize this conversation briefly."},
            {"role": "user", "content": str(events)}
        ]

        summary = openai.ChatCompletion.create(
            model="gpt-4o-mini",
            messages=summary_prompt
        ).choices[0].message.content

        finalize_session(session_id, summary, duration)
        await websocket.close()
from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def root():
    return {"message": "Server is running"}
