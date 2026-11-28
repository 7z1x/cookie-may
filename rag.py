import time
import re
from pathlib import Path 

from dotenv import load_dotenv
from google import genai
from google.genai import types


folder = Path(__file__).parent
load_dotenv(folder / ".env")
client = genai.Client()  

text = (folder / "pengetahuan.txt").read_text(encoding="utf-8")
potongan = [p.strip() for p in text.split("\n\n") if p.strip()]

def embed(daftar_teks):
    isi = [types.Content(parts=[types.Part.from_text(text=t)]) for t in daftar_teks]
    hasil = client.models.embed_content(model="gemini-embedding-2", contents=isi)
    return [e.values for e in hasil.embeddings]

print("Membuat vektor embedding...")
vektor = embed([f"title: name | text: {p}" for p in potongan])


def kata(kalimat):
    return set(re.findall(r"\w+", kalimat.lower()))

def cari(pertanyaan, jumlah=3):
    q = embed([f"task: search result | query: {pertanyaan}"])[0]
    kata_tanya = kata(pertanyaan)

    hasil = []
    for angka, isi in zip(vektor, potongan):
        makna = sum(a * b for a, b in zip(angka, q))
        cocok = len(kata_tanya & kata(isi)) / max(len(kata_tanya), 1)
        hasil.append((makna + 0.5 * cocok, isi))

    hasil.sort(reverse=True)
    return [isi for skor, isi in hasil [:jumlah]]

def rapikan(pertanyaan):
    prompt = f"""Tulis ulang pertanyaan pembeli ini dalam bahasa Indonesia baku.
Jelaskan singkatan atau bahasa gaul. Jawab dengan hasilnya saja.

Pertanyaan: {pertanyaan}"""
    respons = client.interactions.create(model="gemini-3.5-flash-lite", input=prompt)
    return respons.output_text

def jawab(pertanyaan):
    mulai = time.time()
    konteks = "\n\n".join(cari(rapikan(pertanyaan)))
    print(f"cari: {time.time() - mulai:.1f} detik")
    prompt = f"""kamu adminn toko baju Cookie May. Jawab singkat dan ramah.
Gunakan hanya informasi di CATATAN. kalau Jawaabannya tidak ada, bilang
belum tahu dan arahkan ke email toko: hello@cookiemay.example.

CATATAN:
{konteks}

PERTANYAAN: {pertanyaan}"""
    mulai = time.time()
    respons = client.interactions.create(model="gemini-3.5-flash-lite", input=prompt)
    print(f"jawab: {time.time() - mulai:.1f} detik")
    return respons.output_text

if __name__ == "__main__":
    print("Siap. Ketik 'Keluar'untuk berhenti.")
    while True:
        tanya = input("\nPertanyaan: ").strip()
        if tanya.lower()  == "keluar":
            break
        if tanya:
            print(jawab(tanya))