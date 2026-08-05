# api.md — Spesifikasi REST API SawtQari

Base URL (dev): `http://localhost:8000/api`
Format: JSON. Semua timestamp ISO 8601.

---

## 1. Health
`GET /health` → `{ "status": "ok" }`

---

## 2. Qari

### `GET /qari`
Query params: `search`, `category`, `country`, `page`, `page_size`
```json
{
  "items": [
    { "id": "uuid", "name": "...", "name_arabic": "...", "country": "...", "category": "...", "photo_url": null }
  ],
  "total": 42, "page": 1, "page_size": 20
}
```

### `POST /qari`
```json
{ "name": "...", "name_arabic": "...", "country": "...", "category": "...", "photo_url": null }
```
→ 201, object qari lengkap dengan `id`.

### `GET /qari/{id}` → detail qari + ringkasan jumlah dataset/embedding

### `PUT /qari/{id}` → update field (partial allowed)

### `DELETE /qari/{id}`
Menghapus qari beserta **semua dataset & embedding terkait** (cascade). Response harus eksplisit meminta konfirmasi di FE sebelum call ini (destruktif, ireversibel).

---

## 3. Dataset

### `GET /qari/{qari_id}/datasets`
```json
{ "items": [ { "id": "uuid", "name": "...", "status": "done", "segment_count": 12, "uploaded_at": "..." } ] }
```

### `POST /qari/{qari_id}/datasets`
`multipart/form-data`: `file` (audio), `name` (string)
→ 202 Accepted, `{ "id": "uuid", "status": "pending" }` — proses berjalan async, FE polling status via endpoint di bawah.

### `GET /datasets/{id}`
```json
{
  "id": "uuid", "qari_id": "uuid", "name": "...", "status": "processing",
  "segment_count": 8, "uploaded_at": "...", "processed_at": null,
  "failure_reason": null
}
```

### `DELETE /datasets/{id}`
Trigger soft-delete embedding + `remove_ids()` FAISS (lihat `database.md` §3). → 204.

### `GET /datasets/{id}/logs`
Riwayat `upload_log` untuk dataset ini (debug preprocessing).

---

## 4. Recognition

### `POST /recognition/microphone`
`multipart/form-data`: `audio` (blob, 15–20 detik)
```json
{
  "result": {
    "qari_id": "uuid",
    "name": "...",
    "category": "...",
    "confidence": 96.2,
    "confidence_label": "Sangat yakin"
  },
  "top5": [
    { "rank": 1, "qari_id": "uuid", "name": "...", "score": 96.2, "matched_segments": "8/10" },
    { "rank": 2, "...": "..." }
  ],
  "model_version": "ecapa-tdnn-v1",
  "history_id": "uuid"
}
```
Jika confidence <85%, `result.qari_id` = `null` dan tampilkan pesan "Suara tidak ditemukan dalam dataset." di FE (bukan error HTTP — tetap 200).

### `POST /recognition/youtube`
```json
{ "url": "https://youtube.com/watch?v=..." }
```
→ 202 Accepted, `{ "job_id": "uuid", "status": "downloading" }` (async karena bisa lama)

### `GET /recognition/youtube/{job_id}`
Polling status:
```json
{ "job_id": "uuid", "status": "analyzing", "progress_stage": "generating_embedding" }
```
Status akhir `status: "done"` → body sama seperti response `/recognition/microphone`.

---

## 5. Riwayat

### `GET /recognition/history`
Query params: `mode`, `date_from`, `date_to`, `page`, `page_size`
```json
{ "items": [ { "id": "uuid", "mode": "microphone", "result_name": "...", "confidence": 96.2, "created_at": "..." } ], "total": 10 }
```

---

## 6. Dashboard

### `GET /dashboard/summary`
```json
{
  "total_qari": 42,
  "total_dataset": 87,
  "total_embedding": 1240,
  "total_recognition": 310,
  "datasets_processing": 2
}
```

---

## 7. Config

### `GET /config`
```json
{
  "confidence_threshold_high": 95,
  "confidence_threshold_medium": 85,
  "active_model_version": "ecapa-tdnn-v1",
  "youtube_sampling_duration_seconds": 120
}
```

### `PUT /config`
Update satu/lebih key di atas (lihat `database.md` tabel `app_config`). Dipakai untuk kalibrasi threshold tanpa redeploy (sesuai `agent.md` §5.4).

---

## 8. Konvensi Error
```json
{ "error": { "code": "DATASET_TOO_SHORT", "message": "Durasi audio kurang dari minimum 30 detik." } }
```
- 400: validasi input gagal (termasuk validasi kualitas dataset)
- 404: resource tidak ditemukan
- 422: format request salah
- 500: error tak terduga (jangan bocorkan stack trace ke response, log saja di server)

Kode error didefinisikan konsisten (enum di backend), agar FE bisa menampilkan pesan yang sesuai tanpa parsing string bebas.
