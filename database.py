
import os
from supabase import create_client
from dotenv import load_dotenv

load_dotenv()

supabase = create_client(
    os.getenv("SUPABASE_URL"),
    os.getenv("SUPABASE_KEY")
)

def create_session(session_id, user_id):
    supabase.table("sessions").insert({
        "session_id": session_id,
        "user_id": user_id
    }).execute()

def log_event(session_id, role, content):
    supabase.table("session_events").insert({
        "session_id": session_id,
        "role": role,
        "content": content
    }).execute()

def fetch_events(session_id):
    res = (
        supabase.table("session_events")
        .select("role, content")
        .eq("session_id", session_id)
        .order("created_at")
        .execute()
    )
    return res.data

def finalize_session(session_id, summary, duration):
    supabase.table("sessions").update({
        "summary": summary,
        "duration_seconds": duration,
        "end_time": "now()"
    }).eq("session_id", session_id).execute()
