# SawtQari — Dokumentasi Proyek

Aplikasi web personal untuk mengenali identitas qari dari suara (Speaker Recognition), tema Islami hijau/putih/hitam dengan dark & light mode.

## Daftar Dokumen
| File | Isi |
|---|---|
| [`PRD.md`](./PRD.md) | Spesifikasi produk lengkap, hasil revisi & keputusan desain |
| [`planning.md`](./planning.md) | Roadmap fase pengembangan, checklist, keputusan terbuka |
| [`agent.md`](./agent.md) | Panduan kerja untuk AI coding agent (konvensi, aturan domain, larangan) |
| [`design.md`](./design.md) | Design system — palet warna, tipografi, komponen, motif Islami |
| [`architecture.md`](./architecture.md) | Arsitektur sistem, alur data, deployment |
| [`database.md`](./database.md) | Skema PostgreSQL & desain index FAISS |
| [`api.md`](./api.md) | Spesifikasi endpoint REST API |

## Urutan Baca yang Disarankan
1. `PRD.md` — pahami dulu apa yang dibangun dan kenapa
2. `planning.md` — tahu fase kerja saat ini
3. `architecture.md` + `database.md` + `api.md` — detail teknis implementasi
4. `design.md` — saat mengerjakan UI
5. `agent.md` — dibaca AI agent setiap kali mulai sesi kerja baru di repo ini

## Prioritas Jika Ada Konflik Antar Dokumen
`PRD.md` > `planning.md` > dokumen teknis lainnya (`architecture.md`, `database.md`, `api.md`, `design.md`).
