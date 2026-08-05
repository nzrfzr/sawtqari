# database.md — Skema Data SawtQari

## 1. PostgreSQL — Tabel

### `qari`
| Kolom | Tipe | Keterangan |
|---|---|---|
| id | UUID (PK) | |
| name | VARCHAR | Nama latin |
| name_arabic | VARCHAR | Nama dalam huruf Arab |
| country | VARCHAR | |
| category | ENUM `qari_category` | `rawafed`, `injaz`, `hub_media`, `fit` (diputuskan 2026-08-05 — lihat PRD §3.2) |
| photo_url | TEXT (nullable) | |
| created_at | TIMESTAMPTZ | |
| updated_at | TIMESTAMPTZ | |

### `dataset`
| Kolom | Tipe | Keterangan |
|---|---|---|
| id | UUID (PK) | |
| qari_id | UUID (FK → qari.id) | |
| name | VARCHAR | Nama dataset (misal "Rekaman Masjid Nabawi 2020") |
| status | ENUM | `pending`, `processing`, `done`, `failed` |
| segment_count | INTEGER | Jumlah segmen hasil VAD |
| uploaded_at | TIMESTAMPTZ | |
| processed_at | TIMESTAMPTZ (nullable) | |
| failure_reason | TEXT (nullable) | Diisi kalau status=failed |
| audio_hash | VARCHAR(64) (nullable) | Hash kasar envelope audio untuk deteksi duplikat saat upload (PRD §3.3) |

### `dataset_segment`
| Kolom | Tipe | Keterangan |
|---|---|---|
| id | UUID (PK) | |
| dataset_id | UUID (FK → dataset.id) | |
| duration_seconds | FLOAT | |
| order_index | INTEGER | Urutan segmen dalam dataset asal |

### `embedding`
| Kolom | Tipe | Keterangan |
|---|---|---|
| id | UUID (PK) | Sama dengan ID yang dipakai di FAISS `IndexIDMap` (via integer mapping, lihat §3) |
| segment_id | UUID (FK → dataset_segment.id) | |
| qari_id | UUID (FK → qari.id) | Denormalisasi sengaja untuk query cepat saat voting |
| model_version | VARCHAR | misal `ecapa-tdnn-v1` — **wajib**, dasar pemisahan index FAISS |
| is_active | BOOLEAN | Default `true`. Diset `false` saat soft-delete (lihat `architecture.md` §FAISS delete) |
| created_at | TIMESTAMPTZ | |

### `recognition_history`
| Kolom | Tipe | Keterangan |
|---|---|---|
| id | UUID (PK) | |
| mode | ENUM | `microphone`, `youtube` |
| input_reference | TEXT (nullable) | URL YouTube jika mode=youtube; kosong untuk mikrofon |
| result_qari_id | UUID (FK → qari.id, nullable) | Null jika "tidak ditemukan" |
| confidence | FLOAT | |
| top5_json | JSONB | Snapshot Top-5 kandidat saat itu (lihat format PRD §7) |
| model_version | VARCHAR | Model yang dipakai saat recognition ini |
| created_at | TIMESTAMPTZ | |

### `upload_log`
| Kolom | Tipe | Keterangan |
|---|---|---|
| id | UUID (PK) | |
| dataset_id | UUID (FK → dataset.id) | |
| step | VARCHAR | misal `convert`, `vad`, `embedding`, `save_faiss` |
| status | ENUM | `success`, `failed` |
| message | TEXT (nullable) | |
| logged_at | TIMESTAMPTZ | |

### `app_config`
Tabel key-value sederhana untuk setting yang harus configurable (bukan hardcode), sesuai `agent.md` §5.4:
| Kolom | Tipe | Keterangan |
|---|---|---|
| key | VARCHAR (PK) | misal `confidence_threshold_high`, `confidence_threshold_medium`, `active_model_version`, `youtube_sampling_duration_seconds` |
| value | TEXT | |
| updated_at | TIMESTAMPTZ | |

---

## 2. Relasi (ringkas)
```
qari (1) ──< (N) dataset (1) ──< (N) dataset_segment (1) ──< (1) embedding
qari (1) ──< (N) recognition_history
dataset (1) ──< (N) upload_log
```

---

## 3. FAISS — Desain Index

### Struktur
- Index dasar: `IndexFlatIP` (inner product / cosine similarity setelah normalisasi vector) — cukup untuk skala personal (puluhan ribu vector), tidak perlu index approximate (IVF/HNSW) kecuali nanti data membesar signifikan.
- Dibungkus `IndexIDMap` agar tiap vector punya ID eksplisit yang match dengan `embedding.id` (dikonversi ke integer 64-bit, misal via hash UUID atau auto-increment counter terpisah yang dipetakan di kolom tambahan `embedding.faiss_id`).
- **Satu file index per `model_version`** — contoh: `faiss_index/ecapa-tdnn-v1.index`. Saat model baru aktif, index baru dibuat terpisah, tidak menimpa yang lama (jaga kompatibilitas mundur selama masa transisi).

### Operasi
| Operasi | Implementasi |
|---|---|
| Insert embedding baru | `index.add_with_ids(vector, faiss_id)` |
| Hapus embedding (dataset dihapus) | 1) `embedding.is_active = false` di PostgreSQL 2) `index.remove_ids(faiss_id)` |
| Rebuild index (maintenance) | Cron job periodik: baca semua `embedding WHERE is_active=true AND model_version=X`, bangun ulang index dari nol, replace file lama — jaring pengaman kalau ada drift antara PostgreSQL & FAISS |
| Search | `index.search(query_vector, k=5)` → dapat `faiss_id` + skor → join ke PostgreSQL untuk detail qari |

### Load ke memory
Karena skala personal (puluhan ribu embedding, bukan jutaan), index bisa di-load penuh ke memory saat startup service — tidak perlu sharding atau on-disk search khusus.

---

## 4. Migrasi Skema
Gunakan **Alembic**. Setiap perubahan skema (termasuk perubahan `category` enum, kolom baru) harus lewat migration file, jangan ubah manual di DB — penting karena `embedding.model_version` dan `app_config` akan sering disentuh saat eksperimen model.
