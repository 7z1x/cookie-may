"""Server entry point: every endpoint is here."""

import hmac
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Header, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import ValidationError

from app import chat, clients, config
from app.schemas import ChatRequest, Report

log = logging.getLogger("uvicorn.error")


@asynccontextmanager
async def lifespan(_: FastAPI):
    # stop early if .env is incomplete
    for name in config.REQUIRED_ENV:
        config.env(name)
    yield


app = FastAPI(title="Cookie May Chatbot", lifespan=lifespan)


@app.post("/chat")
def chat_http(data: ChatRequest):
    try:
        return {"answer": chat.handle_message(data.message, data.session_id)}
    except Exception:
        log.exception("Failed to create an answer")
        raise HTTPException(status_code=500, detail="Failed to create an answer") from None


@app.websocket("/ws")
async def chat_ws(ws: WebSocket):
    await ws.accept()
    try:
        while True:
            text = await ws.receive_text()
            try:
                data = ChatRequest.model_validate_json(text)
                reply = await run_in_threadpool(chat.handle_message, data.message, data.session_id)
                await ws.send_json({"answer": reply})
            except ValidationError:
                await ws.send_json({"error": "Invalid message"})
            except Exception:
                log.exception("Failed to create an answer")
                await ws.send_json({"error": "Failed to create an answer"})
    except WebSocketDisconnect:
        log.info("WebSocket closed")


@app.post("/webhook/evaluations")
def receive_evaluations(data: Report, x_webhook_secret: str = Header(default="")):
    secret = config.env("WEBHOOK_SECRET")
    if not hmac.compare_digest(x_webhook_secret.encode(), secret.encode()):
        raise HTTPException(status_code=401, detail="Wrong secret")

    clients.redis_client().set("evaluation:latest", data.model_dump_json(), ex=config.REPORT_TTL)
    log.info("Webhook: received %s evaluations", len(data.results))
    return {"received": len(data.results)}


@app.get("/")
def home():
    return FileResponse(config.WEB_DIR / "index.html")


# product images
for folder in ["front", "frames"]:
    app.mount(f"/{folder}", StaticFiles(directory=config.WEB_DIR / folder), name=folder)
