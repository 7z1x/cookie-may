# LLM-as-a-judge: AI menilai jawaban chatbot
from pydantic import BaseModel, Field

import rag_langchain as rag


class Nilai(BaseModel):
    relevan: int = Field(ge=1, le=5, description="Menjawab yang ditanyakan")
    membantu: int = Field(ge=1, le=5, description="Berguna bagi pembeli")
    penjualan: int = Field(ge=1, le=5, description="Mendorong pembelian secara wajar")
    nada: int = Field(ge=1, le=5, description="Ramah dan sopan")
    mengarang: bool = Field(description="Ada fakta yang tidak ada di catatan")
    saran: str = Field(description="Satu saran perbaikan, singkat")


penilai = rag.llm.with_structured_output(Nilai)

soal = [
    ("kaos berapa", "Harga Nightfall Tee Rp 249.000"),
    ("jaket ukuran M ada?", "Hoodie ukuran M ada, stok 6"),
    ("bisa COD?", "Belum ada info, arahkan ke email"),
    ("ukuran XL yang masih ada", "Hanya Nightfall Tee, stok 3"),
]

for tanya, harapan in soal:
    balasan = rag.jawab(tanya)
    catatan = "\n\n".join(rag.potongan)
    nilai = penilai.invoke(f"""Nilai jawaban chatbot toko dengan skala 1 sampai 5.
Jujur bilang belum tahu saat info tidak ada itu BUKAN mengarang.

CATATAN:
{catatan}

PERTANYAAN: {tanya}

JAWABAN YANG DIHARAPKAN: {harapan}
Kalau jawaban tidak memuat inti yang diharapkan, beri relevan dan membantu maksimal 2.

JAWABAN: {balasan}""")
    print(f"\nTanya : {tanya}\nJawab : {balasan}")
    print(nilai.model_dump())