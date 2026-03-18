"""
ChatGPT Export → Personal Assistant Knowledge Base
FastAPI application with:
  POST /upload       — receive conversations.json files + optional API key
  GET  /stream/{id}  — SSE stream of processing progress
  GET  /download/{id} — serve the finished ZIP
  GET  /            — upload UI
"""

from __future__ import annotations

import asyncio
import os
import time
import uuid
from typing import Dict

from dotenv import load_dotenv
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import (
    FileResponse,
    HTMLResponse,
    Response,
    StreamingResponse,
)
from fastapi.templating import Jinja2Templates
from starlette.requests import Request

load_dotenv()

app = FastAPI(title="ChatGPT Profile Extractor")
templates = Jinja2Templates(directory="templates")

# In-memory session store: session_id → state dict
# State keys: status, progress (list of str), zip_bytes, error
sessions: Dict[str, dict] = {}


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.post("/upload")
async def upload(
    files: list[UploadFile] = File(...),
    gemini_key: str = Form(default=""),
    anthropic_key: str = Form(default=""),
):
    """
    Accept one or more conversations.json files plus provider keys.
    Gemini takes priority; falls back to Anthropic.
    Returns a session_id; client then connects to /stream/{session_id}.
    """
    if not files:
        raise HTTPException(status_code=400, detail="No files uploaded.")

    resolved_gemini    = gemini_key.strip()    or os.getenv("GEMINI_API_KEY", "")
    resolved_anthropic = anthropic_key.strip() or os.getenv("ANTHROPIC_API_KEY", "")

    if not resolved_gemini and not resolved_anthropic:
        raise HTTPException(
            status_code=400,
            detail=(
                "No API key provided. Enter a Gemini or Anthropic API key, "
                "or set GEMINI_API_KEY / ANTHROPIC_API_KEY in your .env file."
            ),
        )

    # Read file contents immediately (UploadFile is not picklable)
    file_contents = []
    for f in files:
        content = await f.read()
        file_contents.append(content)

    session_id = str(uuid.uuid4())
    sessions[session_id] = {
        "status": "queued",
        "progress": [],
        "zip_bytes": None,
        "error": None,
    }

    # Run processing in the background
    asyncio.create_task(
        _process_session(session_id, file_contents, resolved_gemini, resolved_anthropic)
    )

    return {"session_id": session_id}


@app.get("/stream/{session_id}")
async def stream(session_id: str):
    """Server-Sent Events stream for processing progress."""
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found.")

    async def event_generator():
        last_sent = 0
        while True:
            session = sessions.get(session_id, {})
            msgs = session.get("progress", [])

            # Send any new messages
            for msg in msgs[last_sent:]:
                yield f"data: {msg}\n\n"
                last_sent += 1

            status = session.get("status", "")
            if status == "done":
                yield "data: __DONE__\n\n"
                break
            elif status == "error":
                err = session.get("error", "Unknown error")
                yield f"data: __ERROR__ {err}\n\n"
                break

            await asyncio.sleep(0.4)

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )


@app.get("/download/{session_id}")
async def download(session_id: str):
    """Serve the finished ZIP file."""
    session = sessions.get(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found.")
    if session["status"] != "done":
        raise HTTPException(status_code=400, detail="Processing not complete.")

    zip_bytes = session["zip_bytes"]
    return Response(
        content=zip_bytes,
        media_type="application/zip",
        headers={
            "Content-Disposition": "attachment; filename=profile_documents.zip"
        },
    )


# ---------------------------------------------------------------------------
# Background processing
# ---------------------------------------------------------------------------


async def _process_session(
    session_id: str,
    file_contents: list[bytes],
    gemini_key: str,
    anthropic_key: str,
) -> None:
    session = sessions[session_id]
    session["status"] = "running"

    def progress(msg: str) -> None:
        session["progress"].append(msg)

    try:
        import io

        from processor.loader import load_conversations
        from processor.privacy_filter import filter_conversations
        from processor.analyzer import run_pipeline

        # --- Step 1: Load & merge ---
        progress("Loading and merging conversation files …")
        file_ios = [io.BytesIO(c) for c in file_contents]
        conversations, load_stats = load_conversations(file_ios)

        progress(
            f"Loaded {load_stats['loaded']} conversations "
            f"({load_stats['duplicates_skipped']} duplicates removed, "
            f"{load_stats['empty_skipped']} empty skipped)"
        )

        if not conversations:
            raise ValueError(
                "No valid conversations found. "
                "Make sure you uploaded a ChatGPT conversations.json export."
            )

        # --- Step 2: Privacy filter ---
        progress("Running privacy filter …")
        char_convs, ephemeral_convs, filter_stats = filter_conversations(conversations)
        progress(
            f"Privacy filter: {filter_stats['character_defining']} character-defining, "
            f"{filter_stats['ephemeral_removed']} ephemeral conversations removed"
        )

        if not char_convs:
            raise ValueError(
                "All conversations were classified as ephemeral. "
                "Nothing to analyse — check your export file."
            )

        # --- Step 3: AI analysis pipeline ---
        provider = "Gemini" if gemini_key else "Anthropic"
        progress(f"Starting {provider} analysis on {len(char_convs)} conversations …")
        zip_bytes = await run_pipeline(
            conversations=char_convs,
            progress=progress,
            gemini_key=gemini_key,
            anthropic_key=anthropic_key,
        )

        session["zip_bytes"] = zip_bytes
        session["status"] = "done"
        progress("All documents generated. Click Download to get your ZIP.")

    except Exception as exc:
        session["status"] = "error"
        session["error"] = str(exc)
        session["progress"].append(f"Error: {exc}")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
