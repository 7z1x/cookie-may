import re
import redis

import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain_postgres import PGVector

folder = Path(__file__).parent
load_dotenv(folder / ".env")
kunci = os.environ["GEMINI_API_KEY"]

# 1. Baca dan potong catatan toko
teks = (folder / "pengetahuan.txt").read_text(encoding="utf-8")
potongan = [p.strip() for p in teks.split("\n\n") if p.strip()]

# 2. Masukkan ke PostgreSQL + pgvector
embedding = GoogleGenerativeAIEmbeddings(model="gemini-embedding-2", google_api_key=kunci)
database = PGVector(
    embeddings=embedding,
    collection_name="cookie_may",
    connection=os.environ["DATABASE_URL"],
    pre_delete_collection=True,  # isi ulang supaya sama dengan pengetahuan.txt
)

print("Menyiapkan database...")
database.add_texts(
    texts=[f"title: none | text: {p}" for p in potongan],
    metadatas=[{"asli": p} for p in potongan],
    ids=[str(i) for i in range(len(potongan))],
)

llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite", google_api_key=kunci, timeout=60, max_retries=2
)


# 3. Cari catatan paling cocok
def cari(pertanyaan, jumlah=3):
    hasil = database.similarity_search(
        f"task: search result | query: {pertanyaan}", k=jumlah
    )
    return [h.metadata["asli"] for h in hasil]


# 4. Jawab, dengan ingatan obrolan
def tanya_gemini(pertanyaan, riwayat=None):
    riwayat = riwayat or []

    # pertanyaan pembeli sebelumnya ikut dipakai untuk mencari
    sebelumnya = [r["isi"] for r in riwayat if r["siapa"] == "me"][-1:]
    konteks = "\n\n".join(cari(" ".join(sebelumnya + [pertanyaan])))

    obrolan = "\n".join(
        ("Pembeli: " if r["siapa"] == "me" else "Admin: ") + r["isi"] for r in riwayat
    )

    prompt = f"""Kamu admin toko baju Cookie May. Jawab singkat dan ramah.
Gunakan hanya informasi di CATATAN untuk fakta toko. Kalau tidak ada,
bilang belum tahu dan arahkan ke email: hello@cookiemay.example.
Kalau tidak jelas produk mana yang dimaksud, tanya balik dan sebutkan pilihannya.

CATATAN:
{konteks}

OBROLAN SEBELUMNYA:
{obrolan}

PERTANYAAN: {pertanyaan}"""
    return llm.invoke(prompt).text

r = redis.from_url(os.environ["REDIS_URL"], decode_responses=True)

for kunci_lama in r.scan_iter("cache:*"):
    r.delete(kunci_lama)


def jawab(pertanyaan, riwayat=None):
    if riwayat:
        return tanya_gemini(pertanyaan, riwayat)
    
    kunci = "cache:" + " ".join(re.findall(r"\w+", pertanyaan.lower()))

    simpanan = r.get(kunci)
    if simpanan:
        print("Dari Contekan")
        return simpanan
    
    print("Tanya Gemini")
    balasan = tanya_gemini(pertanyaan)
    r.set(kunci, balasan, ex=300)
    return balasan


if __name__ == "__main__":
    riwayat = []
    print("Siap. Ketik 'keluar' untuk berhenti.")
    while True:
        tanya = input("\nPertanyaan: ").strip()
        if tanya.lower() == "keluar":
            break
        if tanya:
            balasan = jawab(tanya, riwayat)
            print(balasan)
            riwayat += [{"siapa": "me", "isi": tanya}, {"siapa": "bot", "isi": balasan}]
            riwayat = riwayat[-6:]