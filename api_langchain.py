import json
from pathlib import Path

import traceback

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

import rag_langchain as rag

folder = Path(__file__).parent
app = FastAPI()

class Chat(BaseModel):
    pesan: str = Field(min_length=1, max_length=500)
    session_id: str = Field(pattern=r"^[0-9a-fA-F-]{36}$")


@app.post("/chat")
def chat(data: Chat):
    try:
        kunci = "session:" + data.session_id

        simpanan = rag.r.get(kunci)
        riwayat = json.loads(simpanan) if simpanan else []

        jawaban = rag.jawab(data.pesan, riwayat)

        riwayat.append({"siapa": "me", "isi": data.pesan})
        riwayat.append({"siapa": "bot", "isi": jawaban})
        rag.r.set(kunci, json.dumps(riwayat[-6:]), ex=1800)

        return {"jawaban": jawaban}
    except Exception as error:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Gagal membuat jawaban")


@app.get("/")
def halaman():
    return FileResponse(folder / "index.html")


# gambar produk
for nama in ["front", "frames"]:
    if (folder / nama).is_dir():
        app.mount(f"/{nama}", StaticFiles(directory=folder / nama), name=nama)