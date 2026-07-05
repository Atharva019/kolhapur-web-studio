from fastapi import FastAPI, HTTPException

from src.db.client import get_supabase

app = FastAPI(title="ai-website-agent")


@app.get("/health")
def health():
    try:
        get_supabase().table("packages").select("id").limit(1).execute()
    except Exception as e:  # any failure = not healthy, reason in body
        raise HTTPException(status_code=503, detail=f"db unreachable: {e}")
    return {"status": "ok", "db": True}
