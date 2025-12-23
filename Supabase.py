import os
from dotenv import load_dotenv
from supabase import create_client, Client

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    raise RuntimeError("SUPABASE_URL / SUPABASE_KEY missing in .env")

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)


async def create_session(user_id: str | None = None) -> str:
    data = {"user_id": user_id}
    res = supabase.table("session_metadata").insert(data).execute()
    return res.data[0]["id"]  # uuid


async def log_event(session_id: str, role: str, content: str, event_type: str):
    supabase.table("event_log").insert(
        {
            "session_id": session_id,
            "role": role,
            "content": content,
            "event_type": event_type,
        }
    ).execute()


async def finalize_session(session_id: str, summary: str):
    # compute duration from DB
    meta = (
        supabase.table("session_metadata")
        .select("start_time")
        .eq("id", session_id)
        .single()
        .execute()
        .data
    )
    from datetime import datetime, timezone

    start = datetime.fromisoformat(meta["start_time"].replace("Z", "+00:00"))
    end = datetime.now(timezone.utc)
    duration = int((end - start).total_seconds())

    supabase.table("session_metadata").update(
        {
            "end_time": end.isoformat(),
            "summary": summary,
            "duration_seconds": duration,
        }
    ).eq("id", session_id).execute()
