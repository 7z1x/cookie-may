from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

import rag

folder = Path(__file__).parent
app = FastAPI()

class Chat(BaseModel):
    pesan: str = Field(min_length=1, max_length=500)

@app.post("/chat")
def chat(data: Chat):
    try:
        return {"jawaban": rag.jawab(data.pesan)}
    except Exception as error:
        print("Error:", error)
        raise HTTPException(status_code=500, detail="gagal memuat jawaban")

@app.get("/")
def halaman():
    return FileResponse(folder / "index.html")

for nama in ["front", "frames"]:
    if (folder / nama).is_dir():
        app.mount(f"/{nama}", StaticFiles(directory=folder / nama), name=nama)