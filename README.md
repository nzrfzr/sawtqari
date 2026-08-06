# SawtQari — Speaker Recognition untuk Suara Qari

Aplikasi web **personal single-user** untuk mengenali identitas qari (pembaca Al-Qur'an)
dari suara. Input: link YouTube atau rekaman mikrofon 15–20 detik. Output: nama qari,
confidence, kategori, dan Top-5 kandidat. Tema Islami hijau/putih/hitam dengan dark & light mode.

## Fitur

- **Recognition** — dua mode: rekam mikrofon langsung di browser (hasil ±3 detik) atau tempel link YouTube (video panjang di-sampling otomatis di beberapa titik).
- **Manajemen qari & dataset** — CRUD qari (4 kategori: `rawafed`, `injaz`, `hub_media`, `fit`) + upload audio dengan pipeline otomatis: konversi → normalisasi → validasi kualitas → VAD/segmentasi → embedding.
- **ML** — SpeechBrain ECAPA-TDNN (192-dim) + FAISS; voting antar segmen berbobot similarity, confidence threshold bisa dikalibrasi dari tabel `app_config` tanpa redeploy.
- **Visibilitas** — dashboard statistik, riwayat recognition (filter mode/tanggal), log preprocessing per dataset.
- **Login admin** — halaman manajemen (qari, dataset, log, dashboard) dilindungi login; tools pengenalan & riwayat tetap terbuka untuk siapa saja.
- **Audio aman** — file mentah selalu dihapus setelah diproses; arsip Opus terkompresi disimpan untuk kemungkinan re-embedding di masa depan.

## Tech Stack

| Layer | Teknologi |
|---|---|
| Frontend | Next.js 14 (App Router) + TypeScript + Tailwind CSS |
| Backend | FastAPI + SQLAlchemy 2 async + asyncpg + Alembic |
| ML | PyTorch (CPU) + SpeechBrain ECAPA-TDNN + FAISS |
| Database | PostgreSQL 16 |
| Deployment | Docker Compose (3 service + 4 volume) |

## Instalasi

**Prasyarat:** Docker Desktop (atau Docker Engine + Compose v2).

```powershell
# 1. Salin konfigurasi environment
Copy-Item .env.example .env

# 2. Jalankan seluruh stack (build pertama kali butuh beberapa menit)
docker compose up -d --build

# 3. Cek kesehatan sistem
Invoke-WebRequest http://localhost:8000/health
# -> {"status":"ok","database":"ok"}
```

- Frontend: **http://localhost:3000**
- Backend (REST API + OpenAPI): **http://localhost:8000** (`/docs` untuk UI interaktif)
- Migrasi database berjalan otomatis saat backend start (idempotent).
- Saat pertama kali recognition/upload dijalankan, model ECAPA-TDNN (~80 MB) diunduh
  sekali ke volume `model_cache` — proses pertama terasa lebih lambat, itu wajar.

> Catatan Windows: jika `docker` tidak ditemukan, prepend PATH:
> `$env:Path = "$env:LOCALAPPDATA\Programs\DockerDesktop\resources\bin;" + $env:Path`

## Pemakaian

**Login admin** (untuk mengelola data): klik *Masuk* di header. Akun awal:
username `admin`, password `sawtqari123` — **ganti segera** setelah login pertama,
misalnya lewat PowerShell:

```powershell
# Login dulu (cookie sesi disimpan otomatis di $s), lalu ganti password.
Invoke-WebRequest -Uri "http://localhost:8000/api/auth/login" -Method POST `
  -ContentType "application/json" -Body '{"username":"admin","password":"sawtqari123"}' `
  -SessionVariable s | Out-Null
Invoke-RestMethod -Uri "http://localhost:8000/api/auth/password" -Method PUT `
  -WebSession $s -ContentType "application/json" `
  -Body '{"current_password":"sawtqari123","new_password":"password-baru-anda"}'
```

Recognition & riwayat bisa dipakai tanpa login.

1. **Tambah qari** — halaman *Qari* → isi nama, nama Arab (opsional), negara, kategori.
2. **Upload dataset** — buka detail qari → seret file audio (mp3/wav/m4a/flac/ogg/webm,
   minimal 30 detik, isi tilawah nyata). Status diproses terlihat real-time;
   progres lengkap ada di halaman *Log*.
3. **Kenali suara** — halaman *Recognition*:
   - *Mikrofon*: klik rekam, baca tilawah 15–20 detik, hasil langsung muncul.
   - *YouTube*: tempel URL video → progres "Mengunduh..." lalu "Menganalisis...".
4. Hasil menampilkan nama qari, confidence + label ("Sangat yakin" / "Kemungkinan besar" /
   "Tidak ditemukan kecocokan"), dan tabel Top-5 kandidat. Semua recognition tercatat di
   halaman *Riwayat*.

Kalibrasi threshold confidence (default 95/85) bisa diubah lewat tabel `app_config`
di PostgreSQL tanpa mengubah kode — lihat `decision.md` D19 dan `scripts/validate_embeddings.py`.

## Backup & Restore

Data penting tersebar di 4 volume Docker: database PostgreSQL, index FAISS, arsip audio
Opus, dan cache model. Skrip [`scripts/backup.ps1`](./scripts/backup.ps1) mem-backup
ketiganya yang pertama ke satu folder ber-timestamp (cache model tidak perlu — bisa
diunduh ulang). Jalankan berkala:

```powershell
.\scripts\backup.ps1                 # hasil di ./backups/<timestamp>/
.\scripts\backup.ps1 D:\Backup\Lain  # atau tentukan folder tujuan
```

Restore dijelaskan di bagian komentar skrip tersebut (ringkasnya: `docker compose down`,
kembalikan isi volume, `docker compose up -d`).

## Pengembangan (tanpa Docker)

```powershell
# Backend (butuh Python 3.11+ venv & PostgreSQL lokal)
Set-Location backend
.\.venv\Scripts\python.exe -m ruff check .        # lint
.\.venv\Scripts\python.exe -m pytest -q           # unit test (57 test, tanpa DB/ML)
.\.venv\Scripts\python.exe -m uvicorn app.main:app --port 8000

# Frontend
Set-Location frontend
npm run build    # atau npm run dev

# Uji beban ringan (stack Docker harus hidup)
Set-Location backend; .\.venv\Scripts\python.exe scripts/load_test.py

# Validasi kualitas embedding (stack Docker harus hidup)
docker compose exec backend python scripts/validate_embeddings.py
```

## Struktur Repository

```
├── frontend/          # Next.js app (halaman, komponen, primitives UI)
├── backend/           # FastAPI app (api/services/workers/models/schemas)
│   ├── alembic/       # migration database
│   ├── scripts/       # validate_embeddings.py, load_test.py
│   └── tests/         # unit test (voting, FAISS, audio, kontrak API)
├── scripts/           # backup.ps1
└── docker-compose.yml
```

## Daftar Dokumen

Semua dokumen proyek ada di folder lokal `docs/` (di-git-ignore — tidak ikut repo).

| File | Isi |
|---|---|
| [`docs/PRD.md`](./docs/PRD.md) | Spesifikasi produk lengkap, hasil revisi & keputusan desain |
| [`docs/planning.md`](./docs/planning.md) | Roadmap fase pengembangan, checklist, keputusan terbuka |
| [`docs/AI_CONTEXT.md`](./docs/AI_CONTEXT.md) | Ringkasan status proyek — **baca dulu sebelum menyentuh kode** |
| [`docs/agent.md`](./docs/agent.md) | Panduan kerja untuk AI coding agent (konvensi, aturan domain, larangan) |
| [`docs/design.md`](./docs/design.md) | Design system — palet warna, tipografi, komponen, motif Islami |
| [`docs/architecture.md`](./docs/architecture.md) | Arsitektur sistem, alur data, deployment |
| [`docs/database.md`](./docs/database.md) | Skema PostgreSQL & desain index FAISS |
| [`docs/api.md`](./docs/api.md) | Spesifikasi endpoint REST API |

## Urutan Baca yang Disarankan

1. `PRD.md` — pahami dulu apa yang dibangun dan kenapa
2. `planning.md` — tahu fase kerja saat ini
3. `architecture.md` + `database.md` + `api.md` — detail teknis implementasi
4. `design.md` — saat mengerjakan UI
5. `agent.md` — dibaca AI agent setiap kali mulai sesi kerja baru di repo ini

## Prioritas Jika Ada Konflik Antar Dokumen

`PRD.md` > `planning.md` > dokumen teknis lainnya (`architecture.md`, `database.md`, `api.md`, `design.md`).
