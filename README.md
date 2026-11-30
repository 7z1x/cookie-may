# Cookie May: Chatbot RAG Toko Baju

Chatbot di website toko baju (proyek latihan) yang menjawab berdasarkan catatan toko.

## Fitur
- **RAG**: catatan toko dipotong, diubah jadi embedding (`gemini-embedding-2`), disimpan di PostgreSQL + pgvector (Supabase). Tiga potongan paling cocok dikirim ke Gemini.
- **Cache Redis**: pertanyaan pertama yang sama dijawab dari cache (5 menit).
- **Session Redis**: 6 pesan terakhir diingat (kedaluwarsa 30 menit setelah chat terakhir).
- **WebSocket** `/ws` untuk chat, tersedia juga `POST /chat`.
- **Webhook** `POST /webhook/penilaian`: menerima hasil penilaian dari repo `agent-eval`, dilindungi kata rahasia.

## Teknologi
Python, FastAPI, LangChain, Gemini, pgvector, Redis, HTML/JavaScript.

## Menjalankan
Dibuat dengan Python 3.13.

```
py -3.13 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```

Buat file `.env`:

```
GEMINI_API_KEY=
DATABASE_URL=
REDIS_URL=
WEBHOOK_SECRET=
```

```
.venv\Scripts\python -m uvicorn api_langchain:app
```

Buka http://127.0.0.1:8000

## Evaluasi pencarian
10 soal uji: potongan yang benar ada di urutan pertama 8/10, dan masuk tiga besar 10/10.

## Keterbatasan
- Baru dijalankan di komputer lokal.
- Data toko sangat kecil.
- Hasil penilaian hanya disimpan (laporan terakhir, 1 hari), belum ada halaman untuk melihatnya.
- Belum ada rate limit dan antrean.