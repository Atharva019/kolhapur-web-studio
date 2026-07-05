import logging

from fastapi import FastAPI, HTTPException

from src.db.client import get_supabase

app = FastAPI(title="ai-website-agent")
log = logging.getLogger(__name__)


@app.get("/health")
def health():
    try:
        get_supabase().table("packages").select("id").limit(1).execute()
    except Exception:
        log.exception("health check: db unreachable")  # details stay server-side
        raise HTTPException(status_code=503, detail="db unreachable")
    return {"status": "ok", "db": True}
