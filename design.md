# design.md — Design System SawtQari

## 1. Identitas Visual
SawtQari bertema **Islami**, tenang, dan fungsional — bukan flat generic SaaS dashboard. Nuansa yang dituju: seperti membuka mushaf digital atau aplikasi keislaman premium (mirip nuansa aplikasi Qur'an modern), bukan seperti admin panel biasa.

**Kata kunci desain:** tenang, lapang, hormat (terhadap konten religius), presisi, tidak berlebihan/ramai.

Palet dibatasi 3 warna inti sesuai permintaan: **Hijau, Putih, Hitam** — dimainkan lewat tint/shade, bukan ditambah warna lain (tidak ada emas/kuning kecuali sangat dibutuhkan untuk badge status, itupun minimal).

---

## 2. Palet Warna

### Light Mode
| Token | Hex | Kegunaan |
|---|---|---|
| `--bg-base` | `#FBFDFC` | Background utama halaman |
| `--bg-surface` | `#FFFFFF` | Card, panel, modal |
| `--bg-muted` | `#F0F6F2` | Background sekunder (sidebar, hover state) |
| `--green-primary` | `#0F6D42` | Warna aksi utama (button, link, highlight) |
| `--green-primary-hover` | `#0B5934` | Hover state tombol primary |
| `--green-soft` | `#E3F3E9` | Background badge/tag hijau lembut |
| `--text-primary` | `#111412` | Teks utama (near-black, bukan pure black agar lembut di mata) |
| `--text-secondary` | `#5B655F` | Teks sekunder/caption |
| `--border` | `#DCE6E0` | Border card, divider |

### Dark Mode
| Token | Hex | Kegunaan |
|---|---|---|
| `--bg-base` | `#0A0F0C` | Background utama halaman |
| `--bg-surface` | `#111713` | Card, panel, modal |
| `--bg-muted` | `#161D18` | Background sekunder |
| `--green-primary` | `#34D399` | Warna aksi utama (lebih terang agar kontras di dark) |
| `--green-primary-hover` | `#2BB989` | Hover state tombol primary |
| `--green-soft` | `#173327` | Background badge/tag hijau lembut versi dark |
| `--text-primary` | `#F3F6F4` | Teks utama |
| `--text-secondary` | `#9AA69F` | Teks sekunder/caption |
| `--border` | `#232B26` | Border card, divider |

### Warna Status (dipakai minimal, hanya untuk confidence & status sistem)
| Status | Light | Dark | Kegunaan |
|---|---|---|---|
| Sangat yakin (≥95%) | `--green-primary` | `--green-primary` | Badge confidence tinggi |
| Kemungkinan besar (85–94%) | `#8A8F1F` → gunakan hijau lebih pudar `#5C7A4F` | `#8FB37A` | Badge confidence menengah — tetap dalam keluarga hijau, bukan kuning, agar konsisten 3-warna |
| Tidak ditemukan (<85%) | `#6B6B6B` (abu netral, bukan merah) | `#8A8A8A` | Status netral, bukan alarm-merah — sesuai nuansa tenang, bukan sistem "error" |
| Error teknis (upload gagal, dsb) | `#8C1F1F` (merah tanah, dipakai sangat terbatas) | `#C4514F` | Hanya untuk error teknis sungguhan, bukan hasil recognition rendah |

> Catatan: merah sengaja **tidak** dipakai untuk "confidence rendah" karena itu bukan error — itu hasil normal sistem. Merah dicadangkan khusus untuk error teknis (upload gagal, koneksi putus).

---

## 3. Tipografi

- **Font Latin utama:** `Plus Jakarta Sans` atau `Inter` — clean, modern, mendukung angka tabular (penting untuk confidence score/statistik).
- **Font Arab (nama qari dalam Arab):** `Noto Naskh Arabic` atau `Amiri` — dipilih karena naskh terasa lebih tenang/formal dibanding font arab dekoratif, cocok untuk nama tokoh reciter.

```css
--font-latin: 'Plus Jakarta Sans', 'Inter', sans-serif;
--font-arabic: 'Noto Naskh Arabic', 'Amiri', serif;
```

### Skala
| Level | Ukuran | Weight | Penggunaan |
|---|---|---|---|
| Display | 32–40px | 700 | Judul halaman utama (Dashboard, Recognition result) |
| H1 | 28px | 600 | Judul section |
| H2 | 20px | 600 | Sub-section, judul card |
| Body | 15–16px | 400–500 | Teks umum |
| Caption | 13px | 400 | Metadata, timestamp, label kecil |
| Nama Arab qari | 22–26px | 500 (arabic font) | Selalu ditampilkan berdampingan dengan nama latin, bukan pengganti |

---

## 4. Motif & Elemen Islami (dipakai secukupnya, bukan dekorasi berlebih)
- **Bentuk lengkung (arch):** card utama (misal card hasil recognition, card qari) memakai border-radius besar di sudut atas menyerupai siluet mihrab/lengkung masjid — subtil, bukan literal.
- **Pola geometris tipis:** dipakai hanya sebagai background dekoratif opsional di halaman kosong (empty state) atau header dashboard, opacity rendah (5–8%), warna hijau di atas putih (light) atau hijau redup di atas hitam (dark). Jangan dipakai di area yang mengganggu keterbacaan data.
- **Tidak memakai** ikon bulan-bintang, kubah masjid literal, atau ornamen kaligrafi berat di UI fungsional — cukup di halaman landing/branding kalau ada.
- **Ikon:** gunakan set ikon linear/outline (misal Lucide/Heroicons outline), konsisten stroke width, warna mengikuti `--text-secondary` default dan `--green-primary` saat aktif/selected.

---

## 5. Komponen Kunci

### Button
- **Primary:** background `--green-primary`, teks putih, radius 10px, hover `--green-primary-hover`
- **Secondary/outline:** border `--green-primary`, teks `--green-primary`, background transparan
- **Ghost:** tanpa border, teks `--text-secondary`, hover background `--bg-muted`

### Card Qari
- Foto (jika ada) bulat/rounded-square di kiri atau atas
- Nama Latin (bold) + Nama Arab (font arab, di bawah/samping nama latin)
- Badge kategori (pill kecil, background `--green-soft`, teks `--green-primary`)
- Bendera/nama negara sebagai caption kecil

### Badge Confidence
Pill dengan warna sesuai tabel status §2, selalu disertai teks persentase eksplisit (misal "96% — Sangat yakin"), jangan hanya warna tanpa teks (aksesibilitas).

### Upload Dropzone
- Border dashed `--border`, radius besar, ikon upload di tengah
- State drag-over: border berubah `--green-primary`, background `--green-soft`
- Progress bar horizontal, warna `--green-primary`, dengan label tahap ("Mengonversi...", "Mendeteksi suara...", "Membuat embedding...")

### Recorder (Mode Mikrofon)
- Tombol rekam besar berbentuk lingkaran, warna `--green-primary`, dengan indikator waveform sederhana saat merekam
- Timer countdown 15–20 detik terlihat jelas

### Top-5 Kandidat (hasil recognition)
- List/tabel ringkas, rank #1 ditonjolkan (card lebih besar/highlight hijau), rank #2–5 lebih ringkas dalam list biasa
- Setiap baris: foto kecil, nama, kategori, skor, jumlah segmen cocok (sesuai format PRD §7)

### Dark/Light Mode Toggle
- Toggle icon (matahari/bulan — ini pengecualian yang wajar dan universal, bukan motif islami literal) di header, posisi konsisten di semua halaman, preferensi disimpan (local storage / cookie).

---

## 6. Spacing & Layout
- Grid dasar 8px (spacing selalu kelipatan 8: 8, 16, 24, 32...)
- Max content width halaman utama: 1200px, center-aligned dengan padding horizontal 24px (mobile) – 48px (desktop)
- Card radius standar: 16px untuk card besar, 10px untuk elemen kecil (button, badge, input)
- Shadow minimal — light mode pakai shadow sangat halus (`0 1px 3px rgba(0,0,0,0.06)`), dark mode nyaris tanpa shadow (andalkan perbedaan `--bg-surface` vs `--bg-base` untuk depth)

---

## 7. Aksesibilitas
- Kontras teks minimal WCAG AA di kedua mode (sudah dipertimbangkan di pemilihan hex di atas, tapi wajib dicek ulang saat implementasi dengan tool kontras)
- Semua informasi warna (badge confidence, status) selalu disertai teks, tidak mengandalkan warna saja
- Font Arab harus render dengan baik di ukuran kecil — uji minimal di 16px agar tidak pecah

---

## 8. Contoh Token Tailwind (referensi awal, sesuaikan saat implementasi)
```js
// tailwind.config.ts (cuplikan)
colors: {
  base: 'var(--bg-base)',
  surface: 'var(--bg-surface)',
  muted: 'var(--bg-muted)',
  primary: {
    DEFAULT: 'var(--green-primary)',
    hover: 'var(--green-primary-hover)',
    soft: 'var(--green-soft)',
  },
  text: {
    primary: 'var(--text-primary)',
    secondary: 'var(--text-secondary)',
  },
  border: 'var(--border)',
},
fontFamily: {
  sans: ['Plus Jakarta Sans', 'Inter', 'sans-serif'],
  arabic: ['Noto Naskh Arabic', 'Amiri', 'serif'],
}
```

CSS variables didefinisikan di `:root` (light) dan `.dark` (dark mode class strategy di Tailwind), sesuai tabel §2.
