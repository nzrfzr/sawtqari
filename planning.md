# planning.md — SawtQari

Roadmap pengembangan aplikasi **SawtQari** (Speaker Recognition untuk suara qari). Dokumen ini jadi acuan urutan kerja, bukan spesifikasi teknis detail (lihat `architecture.md`, `database.md`, `api.md`, `design.md`).

---

## 0. Prinsip Kerja
- Personal project, single-user — hindari over-engineering (auth kompleks, multi-tenant, dsb).
- Bangun **vertical slice** dulu (1 qari → 1 dataset → 1 recognition end-to-end) sebelum memperluas fitur.
- Setiap fase harus menghasilkan sesuatu yang bisa dijalankan/dites, bukan cuma kode mentah.
- Model ML & threshold divalidasi dengan data nyata sebelum dianggap "selesai" — jangan asumsikan pretrained model langsung akurat.

---

## Fase 0 — Setup & Fondasi
**Tujuan:** proyek bisa dijalankan lokal, skeleton kosong tapi utuh.

- [x] Setup monorepo: `frontend/` (Next.js + TS + Tailwind), `backend/` (FastAPI)
- [x] Docker Compose: PostgreSQL + FastAPI + Next.js (+ volume untuk FAISS index file)
- [x] Konfigurasi environment variables (`.env.example`)
- [x] Setup linting/formatting (ESLint+Prettier di FE, ruff/black di BE)
- [x] Skema database awal (lihat `database.md`) + migration tool (Alembic)
- [x] Health check endpoint (`GET /health`)
- [x] Setup dasar tema UI (light/dark toggle, palet warna — lihat `design.md`) tanpa konten nyata

**Selesai kalau:** `docker compose up` jalan, FE bisa fetch `/health` dari BE, DB terkoneksi.

> **Status Fase 0 (2026-08-05):** semua item di atas selesai. Docker tidak tersedia di mesin development ini, jadi verifikasi dilakukan lokal tanpa container: ruff bersih, `pytest` 2/2 lulus, `alembic upgrade head --sql` menghasilkan SQL skema penuh, FE build sukses & terbukti fetch `/health` dari BE (status DB "error" hanya karena PostgreSQL belum jalan lokal — di compose, postgres disediakan otomatis). **Tersisa:** jalankan `docker compose up --build` sekali di mesin dengan Docker untuk konfirmasi akhir.

---

## Fase 1 — Manajemen Qari & Dataset (tanpa ML dulu)
**Tujuan:** CRUD penuh untuk qari & dataset, upload pipeline sampai tahap penyimpanan metadata (embedding di-mock/stub dulu).

- [x] CRUD Qari (nama, nama arab, negara, kategori, foto opsional)
- [x] Halaman daftar qari + detail qari
- [x] Upload dataset (audio) → convert WAV → normalisasi → validasi kualitas (durasi/silence/duplikat)
- [x] VAD + segmentasi (tanpa generate embedding asli dulu, bisa pakai dummy vector untuk uji pipeline)
- [x] Job queue/worker asynchronous untuk proses upload (status: pending/processing/done/failed)
- [x] Simpan metadata dataset & segmen ke PostgreSQL
- [x] Hapus audio mentah setelah diproses
- [x] UI status preprocessing real-time (polling atau websocket sederhana)

**Selesai kalau:** bisa tambah qari, upload beberapa file audio, lihat status "selesai diproses", metadata tersimpan benar.

> **Status Fase 1 (2026-08-05):** semua item di atas selesai (embedding masih stub — log step `embedding`, sesuai rencana fase ini; UI edit qari belum dibuat, endpoint `PUT /api/qari/{id}` sudah siap). Kategori qari dikunci: `rawafed`, `injaz`, `hub_media`, `fit` (migration 0002). Terverifikasi: ruff bersih, 9/9 pytest lulus (termasuk unit test VAD/validasi/normalisasi), semua route terdaftar sesuai `api.md`, validasi kategori 422, FE build sukses & halaman `/qari` render. **Tersisa:** uji end-to-end dengan PostgreSQL (butuh Docker / `docker compose up`) — tambah qari → upload audio → status berubah ke "done".

---

## Fase 2 — ML Pipeline Nyata (Embedding + FAISS)
**Tujuan:** ganti stub dengan model ECAPA-TDNN asli, embedding tersimpan di FAISS.

- [ ] Integrasi SpeechBrain ECAPA-TDNN (load model, generate embedding dari segmen audio)
- [ ] Setup FAISS index (`IndexIDMap` + index dasar) dengan kolom `model_version`
- [ ] Simpan embedding ke FAISS + referensi ID ke PostgreSQL
- [ ] **Validasi akurasi model** dengan beberapa qari yang punya cukup sampel (lihat PRD §11) — cek apakah model bisa membedakan mereka dengan wajar
- [ ] Kalibrasi awal confidence threshold berdasarkan hasil validasi (bukan asal pakai 95%/85%)
- [ ] Implementasi hapus dataset → soft-delete embedding → `remove_ids()` FAISS

**Selesai kalau:** dataset yang diupload benar-benar punya embedding asli di FAISS, dan ada catatan hasil validasi akurasi (walau kasar).

---

## Fase 3 — Recognition (Mikrofon & YouTube)
**Tujuan:** fitur inti aplikasi berfungsi end-to-end.

- [ ] Mode Mikrofon: rekam 15–20 detik dari browser → kirim ke backend → embedding → search FAISS
- [ ] Mode YouTube: input URL → download audio (dengan sampling jika video panjang) → embedding → search FAISS
- [ ] Implementasi voting antar segmen (lihat PRD §6.1)
- [ ] Tampilkan hasil: nama qari, kategori, confidence, Top-5 kandidat
- [ ] Pesan "Suara tidak ditemukan" saat confidence <85%
- [ ] Progress terpisah untuk mode YouTube (download vs analisis)
- [ ] Simpan riwayat recognition (waktu, mode, hasil, confidence)

**Selesai kalau:** rekam suara qari yang sudah ada di dataset → hasil recognition benar dengan confidence masuk akal.

---

## Fase 4 — Dashboard & Riwayat
**Tujuan:** visibilitas sistem.

- [ ] Dashboard: total qari, total dataset, total embedding, total recognition, dataset sedang diproses
- [ ] Halaman riwayat recognition (list + filter by mode/tanggal)
- [ ] Logging preprocessing (waktu upload, dataset, jumlah embedding, status) — halaman log sederhana

**Selesai kalau:** semua angka di dashboard sinkron dengan data aktual di DB.

---

## Fase 5 — Polish UI & UX
**Tujuan:** aplikasi terasa rapi, sesuai `design.md` (tema Islami hijau/putih/hitam, dark & light mode).

- [ ] Terapkan design system penuh (komponen, tipografi, spacing)
- [ ] Dark mode / light mode toggle konsisten di semua halaman
- [ ] Loading states, empty states, error states yang jelas
- [ ] Responsive (minimal tablet & desktop, personal use jadi mobile bisa belakangan)
- [ ] Micro-interaction wajar (animasi upload progress, badge confidence berwarna)

---

## Fase 6 — Hardening & Dokumentasi Akhir
- [ ] Testing dasar: unit test untuk voting logic, endpoint utama
- [ ] Uji beban ringan (upload banyak file sekaligus, recognition berkali-kali)
- [ ] Review keputusan §9 PRD (retensi audio untuk re-embedding di masa depan) — putuskan final
- [ ] README lengkap cara instalasi & pemakaian
- [ ] Backup strategy sederhana untuk PostgreSQL + FAISS index (karena personal use, backup manual/cron cukup)

---

## Keputusan Terbuka (perlu diputuskan sebelum/selama development)
| # | Keputusan | Status |
|---|-----------|--------|
| 1 | Simpan audio terkompresi untuk re-embed di masa depan, atau terima harus re-upload saat ganti model? | ⏳ Belum diputuskan |
| 2 | Perlu login sederhana atau cukup akses via jaringan lokal saja? | ⏳ Belum diputuskan |
| 3 | Jumlah kategori qari yang pasti (4 kategori — apa saja?) | ✅ Diputuskan: `rawafed`, `injaz`, `hub_media`, `fit` (lihat PRD §3.2) |
| 4 | Batas durasi video YouTube yang di-sampling vs full-process | ⏳ Perlu didefinisikan |

---

## Out of Scope (untuk sekarang)
- Multi-user / role-based access
- Mobile app native
- Public API untuk pihak ketiga
- Fine-tuning model ML (dipertimbangkan hanya jika akurasi pretrained tidak memadai setelah Fase 2)
