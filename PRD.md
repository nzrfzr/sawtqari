Website Machine Learning Pengenalan Suara Qari


---

## 1. Tujuan
Membangun aplikasi web untuk mengenali identitas qari berdasarkan suara, menggunakan **Speaker Recognition**, untuk kebutuhan riset/koleksi pribadi.

### Input
- Link YouTube
- Rekaman mikrofon

### Output
- Nama qari
- Confidence score
- Kategori
- Top-5 kandidat (default aktif, bukan opsional — lihat §7)
---

## 2. Tech Stack


**Frontend:** Next.js (React), TypeScript, Tailwind CSS
**Backend:** FastAPI (Python)
**Machine Learning:** PyTorch, SpeechBrain (ECAPA-TDNN)
**Database:** PostgreSQL (metadata), FAISS (vector database)

> Catatan: untuk personal use, ECAPA-TDNN bisa jalan cukup baik di CPU (tidak wajib GPU) selama volume qari masih puluhan-ratusan. GPU baru jadi relevan kalau dataset membesar signifikan atau butuh recognition sangat cepat.

---

## 3. Fitur

### 3.1 Dashboard
- Total qari
- Total dataset
- Total embedding
- Total recognition (riwayat)
- Dataset yang sedang diproses (status antrian)

### 3.2 Manajemen Qari
CRUD qari:
- Nama
- Nama Arab
- Negara
- Foto (opsional)
- Kategori (4 kategori):
  - `rawafed` — Rawafed (contoh: Alaa Aqel, Ayoub Musab)
  - `injaz` — Injaz (contoh: Abdul Basit, Abdurrahman Sudais)
  - `hub_media` — Hub Media (contoh: Muhammad Al Faqih)
  - `fit` — Fit (contoh: Abdul Aziz Shuraim)

### 3.3 Manajemen Dataset
- Tambah dataset
- Hapus dataset
- Lihat daftar dataset
- Filter & pencarian
- Status preprocessing

**[BARU] Validasi kualitas dataset saat upload:**
- Durasi minimum per file (rekomendasi: minimal 30 detik bersih suara, karena reciter biasanya butuh cukup panjang untuk representasi embedding yang stabil)
- Deteksi rasio silence berlebih (tolak/warning jika >50% file adalah silence)
- Deteksi kasar audio duplikat (hash audio) agar tidak upload dataset yang sama berulang

Satu qari dapat memiliki banyak dataset.

---

## 4. Pipeline Upload Dataset

1. Upload audio
2. Konversi ke WAV
3. Normalisasi audio
4. **[BARU] Validasi kualitas** (durasi, silence ratio, duplikat — lihat §3.3)
5. Voice Activity Detection (VAD)
6. Potong menjadi banyak segmen
7. Generate embedding — **[BARU] simpan bersama `model_version` yang digunakan** (lihat §9)
8. Simpan embedding ke FAISS
9. Simpan metadata ke PostgreSQL
10. Hapus file audio asli

> Audio mentah tidak disimpan permanen.

Proses ini berjalan **asynchronous** (background job/worker), dengan status yang bisa dipantau di Dashboard.

---

## 5. Struktur Data

```
Qari
└── Dataset
    ├── Nama Dataset
    ├── Tanggal Upload
    ├── Jumlah Segmen
    ├── Status Preprocessing
    └── Embeddings
        ├── Vector
        ├── model_version   [BARU]
        └── is_active       [BARU — untuk soft-delete, lihat §8]
```

---

## 6. Recognition

### Mode YouTube
1. Paste URL
2. Download audio
   - **[BARU]** Jika video panjang (>10 menit), ambil sample potongan (misal 1-2 menit di beberapa titik) alih-alih memproses seluruh durasi, agar waktu proses terkendali
3. Generate embedding (pakai `model_version` yang aktif)
4. Cari di FAISS
5. Voting (lihat §6.1)
6. Tampilkan hasil (termasuk Top-5, lihat §7)

### Mode Mikrofon
1. Rekam 15–20 detik
2. Generate embedding
3. Cari di FAISS
4. Voting
5. Tampilkan hasil

### 6.1 [BARU] Definisi Mekanisme Voting
Karena satu input menghasilkan banyak segmen, dan tiap segmen punya hasil pencarian similarity sendiri di FAISS, aturan votingnya:

1. Setiap segmen menghasilkan Top-K kandidat (misal K=5) beserta cosine similarity-nya.
2. Untuk tiap kandidat qari, hitung **rata-rata similarity** dari semua segmen yang mengarah ke qari tersebut, dibobot dengan proporsi segmen yang "memilih" qari itu.
   - `skor_akhir(qari) = rata-rata(similarity) × (jumlah_segmen_pilih_qari / total_segmen)`
3. Qari dengan skor akhir tertinggi jadi kandidat utama; sisanya masuk Top-5.
4. Ini mencegah satu segmen noise/outlier mendominasi hasil.

### 6.2 [BARU] Target Waktu Recognition — direvisi supaya realistis
- **Mode Mikrofon**: target <3 detik untuk keseluruhan proses (embedding + FAISS search) — realistis karena tidak ada proses download.
- **Mode YouTube**: target <3 detik hanya untuk tahap *embedding + search* setelah audio siap. Waktu download audio dari YouTube dipisahkan sebagai metrik sendiri (tergantung panjang video & koneksi), dan UI menampilkan progress terpisah ("Mengunduh audio..." → "Menganalisis...").

---

## 7. [BARU] Format Top-5 Kandidat
Dijadikan fitur default (bukan opsional), dengan struktur:

| Rank | Nama Qari | Kategori | Skor Akhir | Jumlah Segmen Cocok |
|------|-----------|----------|------------|----------------------|
| 1 | ... | ... | 96.2% | 8/10 |
| 2 | ... | ... | 71.4% | 2/10 |
| ... | | | | |

---

## 8. [BARU] Strategi Hapus Data di FAISS
Masalah: FAISS index standar tidak efisien untuk hapus individual.

**Solusi yang dipilih (sesuai skala personal use):**
- Gunakan `IndexIDMap` yang membungkus index dasar, agar tiap vector punya ID eksplisit yang bisa dipetakan ke baris PostgreSQL.
- Saat dataset dihapus:
  1. Tandai embedding terkait sebagai `is_active = false` di PostgreSQL (soft-delete, cepat)
  2. Panggil `index.remove_ids()` untuk menghapus dari FAISS
  3. Karena skala personal (bukan jutaan vector), rebuild penuh index dari embedding aktif juga masih murah dilakukan secara periodik (misal setiap malam via cron job) sebagai jaring pengaman kalau ada drift

---

## 9. [BARU] Versioning Model ML
Untuk mendukung tujuan "mudah mengganti model ML di masa depan":

- Setiap embedding disimpan dengan kolom `model_version` (misal `ecapa-tdnn-v1`)
- FAISS index dipisah per `model_version` (bisa berupa index file/koleksi terpisah)
- Saat model diganti:
  1. Model baru dijalankan paralel, index baru dibangun dari re-embed seluruh dataset (audio mentah sudah tidak ada, jadi ini **hanya bisa dilakukan jika dataset asli disimpan ulang atau di-reupload** — pertimbangkan menyimpan audio hasil preprocessing terkompresi kecil khusus untuk keperluan re-embedding, atau terima bahwa ganti model = perlu upload ulang dataset)
  2. Setelah index baru siap divalidasi, `model_version` aktif dipindah di config
- **[Trade-off penting untuk didiskusikan]:** kebijakan "hapus audio mentah setelah diproses" (§4) berarti ganti model ML di masa depan = kehilangan kemampuan re-embed tanpa upload ulang. Alternatif: simpan versi audio terkompresi (misal 16kHz mono, ukuran kecil) khusus untuk re-embedding, dihapus hanya jika benar-benar tidak akan ganti model. Ini worth dipertimbangkan mengingat kebutuhan reuse di masa depan.

---

## 10. [DIREVISI] Non-Functional Requirements
Disesuaikan dari skala publik/besar ke skala personal:

- Skalabel untuk puluhan hingga ratusan qari (bukan ribuan — direvisi sesuai konteks personal)
- Mendukung puluhan ribu embedding (bukan jutaan)
- Upload berjalan asynchronous
- Recognition <3 detik untuk tahap embedding+search (lihat §6.2 untuk detail per mode)
- API modular
- Mudah mengganti model ML di masa depan (lihat §9 untuk mekanismenya)
- **[BARU]** Bisa dijalankan di single machine (localhost/home server) tanpa infrastruktur cloud kompleks — cocok untuk deployment personal (Docker Compose: FastAPI + PostgreSQL + Next.js dalam satu compose file)

---

## 11. [BARU] Evaluasi & Validasi Model
Karena ECAPA-TDNN pretrained di-training pada suara percakapan umum (VoxCeleb), bukan bacaan Al-Qur'an dengan karakteristik melodis/tajwid yang khas:

- Sebelum production use, lakukan **validasi akurasi** dengan test set kecil: ambil beberapa qari yang punya banyak sampel, cek apakah model bisa membedakan mereka dengan confidence yang wajar
- Kalibrasi threshold (§12) berdasarkan hasil validasi ini, bukan angka default arbitrary
- Kalau akurasi pretrained model kurang memuaskan, opsional: fine-tuning dengan dataset qari (butuh effort lebih tapi meningkatkan akurasi signifikan untuk domain spesifik ini)

---

## 12. Confidence Threshold
- ≥95%: Sangat yakin
- 85–94%: Kemungkinan besar
- <85%: Tidak ditemukan kecocokan

Jangan memaksakan hasil jika confidence rendah.

> **[BARU]** Angka di atas adalah default awal. Setelah tahap evaluasi (§11), sesuaikan berdasarkan hasil nyata — buat threshold ini configurable (bukan hardcode) supaya gampang di-tuning tanpa redeploy.

---

## 13. Riwayat
Simpan:
- Waktu
- Mode
- Hasil
- Confidence

---

## 14. Logging
Catat:
- Waktu upload
- Dataset
- Jumlah embedding
- Status preprocessing

---

## 15. Arsitektur

```
Frontend (Next.js)
        |
     FastAPI
        |
+------------------------+
|  Recognition Service    |
|  Dataset Worker (async) |
+------------------------+
        |
  FAISS + PostgreSQL
```

---

## 16. Catatan Operasional

Jika dataset dihapus:
- Hapus metadata
- Hapus embedding terkait (soft-delete + `remove_ids`, lihat §8)
- Perbarui indeks FAISS

Jika tidak ada kecocokan:
- Tampilkan "Suara tidak ditemukan dalam dataset."

---

## Ringkasan Perubahan dari v1
| # | Area | Perubahan |
|---|------|-----------|
| 1 | Legal/etika | Disesuaikan untuk personal use, catatan fair-use YouTube |
| 2 | Skala | Diturunkan dari "ribuan qari/jutaan embedding" ke skala personal realistis |
| 3 | Waktu recognition | Target dipisah: mikrofon vs YouTube (download vs proses) |
| 4 | Voting | Mekanisme didefinisikan secara eksplisit (§6.1) |
| 5 | FAISS delete | Strategi `IndexIDMap` + soft-delete + rebuild periodik (§8) |
| 6 | Model versioning | Kolom `model_version`, index terpisah per versi, trade-off audio retention didiskusikan (§9) |
| 7 | Evaluasi model | Ditambahkan tahap validasi akurasi sebelum production (§11) |
| 8 | Validasi dataset | Ditambahkan cek durasi/silence/duplikat saat upload (§3.3) |
| 9 | Top-5 | Dijadikan default, format tabel didefinisikan (§7) |
| 10 | Threshold | Dibuat configurable, bukan hardcode (§12) |
