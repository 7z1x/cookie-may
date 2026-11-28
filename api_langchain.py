from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

import rag_langchain as rag

folder = Path(__file__).parent
app = FastAPI()


class Pesan(BaseModel):
    siapa: Literal["me", "bot"]
    isi: str = Field(max_length=2000)


class Chat(BaseModel):
    pesan: str = Field(min_length=1, max_length=500)
    riwayat: list[Pesan] = Field(default=[], max_length=6)


@app.post("/chat")
def chat(data: Chat):
    try:
        riwayat = [r.model_dump() for r in data.riwayat]
        return {"jawaban": rag.jawab(data.pesan, riwayat)}
    except Exception as error:
        print("Error:", error)
        raise HTTPException(status_code=500, detail="Gagal membuat jawaban")


@app.get("/")
def halaman():
    return FileResponse(folder / "index.html")


# gambar produk
for nama in ["front", "frames"]:
    if (folder / nama).is_dir():
        app.mount(f"/{nama}", StaticFiles(directory=folder / nama), name=nama)