# agent.md — Panduan untuk AI Coding Agent

Dokumen ini adalah instruksi kerja untuk AI agent (Claude Code atau sejenisnya) yang membantu membangun **SawtQari**. Baca ini dulu sebelum mulai coding di repo manapun dalam proyek ini.

---

## 1. Ringkasan Proyek
SawtQari adalah aplikasi web personal (single-user) untuk mengenali identitas qari dari suara, menggunakan speaker recognition (ECAPA-TDNN + FAISS). Detail lengkap ada di `PRD.md`. Roadmap fase kerja ada di `planning.md`.

**Selalu cek `planning.md` untuk tahu sedang di fase mana**, dan jangan implementasi fitur dari fase yang lebih jauh sebelum fase sebelumnya selesai — kecuali diminta eksplisit.

---

## 2. Tech Stack (jangan diganti tanpa alasan kuat)
| Layer | Teknologi |
|---|---|
| Frontend | Next.js (App Router), TypeScript, Tailwind CSS |
| Backend | FastAPI (Python 3.11+) |
| ML | PyTorch, SpeechBrain (ECAPA-TDNN) |
| DB relasional | PostgreSQL |
| Vector search | FAISS |
| Migration | Alembic |
| Container | Docker Compose |

Kalau agent merasa perlu library tambahan, boleh, tapi sebutkan alasannya di commit message/PR description — jangan diam-diam menambah dependency besar (misal ganti FAISS ke Pinecone, atau ganti FastAPI ke Flask).

---

## 3. Struktur Folder (target)
```
sawtqari/
├── frontend/
│   ├── app/                  # Next.js App Router pages
│   ├── components/           # komponen UI reusable
│   ├── lib/                  # API client, utils
│   ├── styles/                # tailwind config, theme tokens
│   └── types/                 # TypeScript types (sinkron dgn backend schema)
├── backend/
│   ├── app/
│   │   ├── api/               # route handlers (per resource: qari, dataset, recognition, dashboard)
│   │   ├── core/               # config, security, settings
│   │   ├── models/             # SQLAlchemy models
│   │   ├── schemas/            # Pydantic schemas
│   │   ├── services/           # business logic (audio processing, embedding, voting, faiss ops)
│   │   ├── workers/            # async job untuk upload dataset & recognition
│   │   └── main.py
│   ├── alembic/
│   └── tests/
├── docs/                       # dokumen ini (planning.md, agent.md, design.md, dll)
└── docker-compose.yml
```

Agent boleh menyesuaikan struktur detail, tapi pertahankan **pemisahan jelas**: route handler tipis, logic bisnis di `services/`, model ML terisolasi (gampang diganti — ini persyaratan eksplisit di PRD §9).

---

## 4. Konvensi Kode

### Backend (Python)
- Format: `black`, lint: `ruff`
- Type hints wajib di semua fungsi publik
- Pydantic schema terpisah dari SQLAlchemy model (jangan expose model DB langsung ke API response)
- Semua endpoint async (`async def`) kecuali ada alasan kuat tidak bisa
- Error handling: gunakan `HTTPException` dengan pesan jelas, jangan biarkan stack trace mentah bocor ke response

### Frontend (TypeScript)
- Komponen fungsional + hooks, tidak pakai class component
- Server Components untuk data-fetching dasar, Client Components untuk interaktivitas (upload, recorder, dsb)
- Semua tipe data API didefinisikan eksplisit di `types/`, jangan pakai `any`
- Styling **hanya** lewat Tailwind utility classes + token dari `design.md` — jangan hardcode warna hex di komponen, pakai CSS variable/theme token

### Umum
- Commit message singkat, deskriptif, bahasa Indonesia atau Inggris konsisten (pilih satu, sarankan Inggris untuk commit message teknis)
- Jangan commit file besar (model weights, audio mentah, `.env`)
- Setiap fitur baru dari `planning.md` → checklist item terkait ditandai selesai

---

## 5. Aturan Khusus Domain (penting, jangan dilanggar)

1. **Audio mentah tidak boleh disimpan permanen** (PRD §4). Setelah pipeline selesai (embedding tersimpan), file audio asli harus dihapus dari storage/tmp. Kecuali keputusan §9 PRD berubah — cek `planning.md` bagian "Keputusan Terbuka" untuk status terkini sebelum implementasi ini.
2. **Model ML harus mudah diganti.** Jangan hardcode nama model di banyak tempat — load dari config, dan setiap embedding harus tersimpan dengan `model_version` (lihat `database.md`).
3. **FAISS delete pakai `IndexIDMap` + `remove_ids()`**, bukan rebuild manual tiap hapus satuan (lihat `database.md` §FAISS).
4. **Threshold confidence harus configurable**, jangan hardcode 95/85 di banyak tempat — satu sumber kebenaran (config/settings table atau env var).
5. **Voting mechanism** ikuti definisi di PRD §6.1 — jangan implementasi voting mayoritas sederhana tanpa bobot similarity, karena itu sudah didiskusikan dan diputuskan tidak dipakai.
6. Proses upload & recognition YouTube itu **async** — jangan bikin request HTTP blocking yang bisa timeout untuk video panjang.

---

## 6. Yang TIDAK boleh dilakukan agent
- Jangan tambah sistem auth kompleks (OAuth multi-provider, RBAC granular) — ini personal project, cukup solusi minimal sesuai keputusan di `planning.md`.
- Jangan optimasi prematur untuk skala "jutaan embedding" — PRD sudah direvisi ke skala personal (§10 PRD v2).
- Jangan menulis kode yang mendownload/menyimpan ulang video YouTube secara permanen untuk didistribusikan ulang — hanya untuk analisis sesaat, sesuai catatan penggunaan wajar di PRD.
- Jangan menambah dependency AI/ML lain di luar SpeechBrain/PyTorch tanpa didiskusikan dulu — mengganti model harus lewat mekanisme versioning yang sudah didefinisikan (§9 PRD), bukan ganti langsung di kode.

---

## 7. Cara Menjalankan Proyek (untuk agent verifikasi kerja sendiri)
```bash
# Setup awal
docker compose up --build

# Migration
docker compose exec backend alembic upgrade head

# Jalankan test backend
docker compose exec backend pytest

# Frontend dev (jika dijalankan terpisah dari compose saat development aktif)
cd frontend && npm run dev
```
Agent sebaiknya menjalankan test/lint yang relevan sebelum menandai suatu task di `planning.md` selesai.

---

## 8. Referensi Dokumen Lain
- `PRD.md` — spesifikasi produk lengkap & keputusan desain
- `planning.md` — roadmap fase & status keputusan terbuka
- `design.md` — design system (warna, tipografi, komponen)
- `architecture.md` — arsitektur sistem & alur data
- `database.md` — skema PostgreSQL & desain FAISS
- `api.md` — spesifikasi endpoint REST API

Kalau ada konflik antar dokumen, urutan prioritas: `PRD.md` > `planning.md` > dokumen teknis lainnya. Kalau agent menemukan konflik, laporkan ke user, jangan diam-diam pilih salah satu.
