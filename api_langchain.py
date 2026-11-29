import hmac
import json
import os
from pathlib import Path

import traceback

from fastapi import FastAPI, Header, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.concurrency import run_in_threadpool
from pydantic import BaseModel, Field, ValidationError

import rag_langchain as rag

folder = Path(__file__).parent
app = FastAPI()

class Chat(BaseModel):
    pesan: str = Field(min_length=1, max_length=500)
    session_id: str = Field(pattern=r"^[0-9a-fA-F-]{36}$")


def proses(data: Chat):
    kunci = "session" + data.session_id

    simpanan = rag.r.get(kunci)
    riwayat = json.loads(simpanan) if simpanan else []

    jawaban = rag.jawab(data.pesan, riwayat)

    riwayat.append({"siapa": "me", "isi": data.pesan})
    riwayat.append({"siapa": "bot", "isi": jawaban})
    rag.r.set(kunci, json.dumps(riwayat[-6:]), ex=1800)

    return jawaban

@app.post("/chat")
def chat(data: Chat):
    try:
        return {"jawaban": proses(data)}
    except Exception as error:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Gagal membuat jawaban")

@app.websocket("/ws")
async def chat_ws(ws: WebSocket):
    await ws.accept()
    try:
        while True:
            teks = await ws.receive_text()
            try:
                data = Chat.model_validate_json(teks)
                jawaban = await run_in_threadpool(proses, data)
                await ws.send_json({"jawaban": jawaban})
            except ValidationError:
                await ws.send_json({"error": "Pesan tidak valid"})
            except Exception as error:
                print("Error:", error)
                await ws.send_json({"error": "Gagal membuat jawaban"})
    except WebSocketDisconnect:
        print("Websocket ditutup")

class Item(BaseModel):
    pertanyaan: str
    jawaban: str
    nilai: dict | None = None
    error: str | None = None

class Laporan(BaseModel):
    hasil: list[Item] = Field(min_length=1, max_length=50)

@app.post("/webhook/penilaian") 
def terima_penilaian(data: Laporan, x_webhook_secret: str = Header(default="")):
    rahasia = os.environ["WEBHOOK_SECRET"]
    if not hmac.compare_digest(x_webhook_secret.encode(), rahasia.encode()):
        raise HTTPException(status_code=401, detail="Rahasia salah")

    rag.r.set("penilaian:terakhir", data.model_dump_json(), ex=86400)
    print("Webhook: terima", len(data.hasil), "penilaian")
    return {"diterima": len(data.hasil)}


@app.get("/")
def halaman():
    return FileResponse(folder / "index.html")


# gambar produk
for nama in ["front", "frames"]:
    if (folder / nama).is_dir():
        app.mount(f"/{nama}", StaticFiles(directory=folder / nama), name=nama)