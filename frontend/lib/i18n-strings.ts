/**
 * Kamus terjemahan antarmuka SawtQari — tiga bahasa: Indonesia (default),
 * Inggris, dan Arab. Semua teks UI yang terlihat user wajib diambil dari sini
 * lewat `t(kunci)` di lib/i18n.tsx, bukan string literal di komponen.
 *
 * Placeholder memakai kurung kurawal, misal "Halaman {page} / {total}".
 * Tipe `TranslationKey` menjamin ketiga bahasa punya kunci yang sama persis
 * (kompile gagal jika ada kunci yang hilang).
 */

export type Lang = "id" | "en" | "ar";

const id = {
  // --- Umum ---
  "common.prev": "Sebelumnya",
  "common.next": "Berikutnya",
  "common.pageInfo": "Halaman {page} / {total}",
  "common.deleting": "Menghapus...",
  "common.cancel": "Batal",

  // --- Navigasi & kerangka halaman ---
  "nav.recognition": "Recognition",
  "nav.history": "Riwayat",
  "nav.dashboard": "Dashboard",
  "nav.qari": "Qari",
  "nav.logs": "Log",
  "nav.login": "Masuk",
  "nav.logout": "Keluar",
  "nav.loggedInAs": "Login sebagai {user}",
  "nav.mainAria": "Navigasi utama",
  "nav.mobileAria": "Navigasi mobile",
  "nav.openMenu": "Buka menu navigasi",
  "nav.closeMenu": "Tutup menu navigasi",
  "footer.credit": "© nzrfzr",
  "language.aria": "Pilih bahasa",
  "theme.toDark": "Aktifkan mode gelap",
  "theme.toLight": "Aktifkan mode terang",

  // --- Pengaturan tampilan (admin, keputusan D37) ---
  "settings.title": "Tampilan",
  "settings.logoMode": "Mode Logo",
  "settings.logoText": "Teks saja",
  "settings.logoTextLogo": "Teks + logo",
  "settings.logoLogo": "Logo saja",
  "settings.saveFailed": "Gagal menyimpan pengaturan tampilan.",

  // --- Beranda = recognition (halaman utama user) ---
  "home.title": "Recognition",

  // --- Studio recognition ---
  "studio.tabMicrophone": "Mikrofon",
  "studio.tabYouTube": "YouTube",
  "studio.micTitle": "Rekam dari Mikrofon",
  "studio.micDesc": "Rekam 15–20 detik suara qari, lalu hasil recognition muncul otomatis.",
  "studio.recordingNote": "Merekam... berhenti otomatis di {seconds} detik.",
  "studio.secondsShort": "dtk",
  "studio.stopAnalyze": "Selesai & Analisis",
  "studio.analyzing": "Menganalisis rekaman...",
  "studio.startRecordAria": "Mulai merekam",
  "studio.clickToRecord": "Klik untuk mulai merekam.",
  "studio.tooShort": "Rekaman terlalu pendek — rekam minimal 5 detik (disarankan 15–20 detik).",
  "studio.micDenied": "Mikrofon tidak dapat diakses — periksa izin mikrofon di browser.",
  "studio.recognitionFailed": "Recognition gagal.",
  "studio.youtubeTitle": "Dari Link YouTube",
  "studio.youtubeDesc":
    "Tempel URL video; audio diunduh lalu dianalisis. Video panjang (>10 menit) cukup diambil sampelnya agar proses cepat.",
  "studio.analyzeBtn": "Analisis",
  "studio.starting": "Memulai...",
  "studio.startFailed": "Gagal memulai recognition.",
  "studio.jobFailed": "Proses recognition gagal.",
  "studio.jobStatusFailed": "Gagal memuat status job.",
  "studio.stageDownload": "Mengunduh audio...",
  "studio.stageAnalyze": "Menganalisis...",

  // --- Hasil recognition ---
  "result.identified": "Qari teridentifikasi",
  "result.notFoundTitle": "Suara tidak ditemukan dalam dataset.",
  "result.notFoundDesc":
    "Confidence tertinggi {confidence}% ({label}). Coba rekam ulang dengan audio yang lebih jelas, atau tambahkan dataset qari baru.",
  "result.top5": "Top-5 Kandidat",
  "result.rank": "Rank",
  "result.qariName": "Nama Qari",
  "result.category": "Kategori",
  "result.finalScore": "Skor Akhir",
  "result.matchedSegments": "Segmen Cocok",
  "result.model": "Model",

  // --- Label confidence (label baku backend dipetakan ke kunci ini) ---
  "confidence.high": "Sangat yakin",
  "confidence.medium": "Kemungkinan besar",
  "confidence.none": "Tidak ditemukan kecocokan",

  // --- Riwayat ---
  "history.title": "Riwayat Recognition",
  "history.modeLabel": "Mode",
  "history.modeAll": "Semua",
  "history.modeMicrophone": "Mikrofon",
  "history.dateFrom": "Dari tanggal",
  "history.dateTo": "Sampai tanggal",
  "history.results": "Hasil",
  "history.emptyTitle": "Belum ada riwayat recognition",
  "history.emptyDesc":
    "Mulai kenali suara qari dari halaman Recognition — hasilnya akan tercatat di sini.",
  "history.colTime": "Waktu",
  "history.colMode": "Mode",
  "history.colResult": "Hasil",
  "history.colConfidence": "Confidence",
  "history.notFound": "Tidak ditemukan",
  "history.loadFailed": "Gagal memuat riwayat.",

  // --- Login admin ---
  "login.title": "Masuk Admin",
  "login.username": "Username",
  "login.password": "Password",
  "login.submit": "Masuk",
  "login.submitting": "Memeriksa...",
  "login.failed": "Login gagal.",
  "gate.checking": "Memeriksa sesi admin...",

  // --- Dashboard admin ---
  "dashboard.title": "Dashboard SawtQari",
  "dashboard.statsLogin": "Statistik hanya tersedia untuk admin —",
  "dashboard.statsLoginLink": "masuk di sini",
  "dashboard.statsLoginNote": "Tools pengenalan & riwayat tetap bisa dipakai tanpa login.",
  "dashboard.statsUnavailable": "Statistik tidak tersedia.",
  "dashboard.statTotalQari": "Total Qari",
  "dashboard.statTotalDataset": "Total Dataset",
  "dashboard.statTotalEmbedding": "Total Embedding",
  "dashboard.statTotalRecognition": "Total Recognition",
  "dashboard.statProcessing": "Sedang Diproses",
  "dashboard.processingNote": "Ada {count} dataset yang sedang diproses — lihat progresnya di halaman",
  "dashboard.viewLogs": "Log Preprocessing",
  "dashboard.healthApi": "API Backend",
  "dashboard.healthDb": "Database (PostgreSQL)",
  "dashboard.apiOkDetail": "Terhubung — /health OK",
  "dashboard.apiDown": "Backend tidak dapat dihubungi.",
  "dashboard.dbConnected": "Terhubung",
  "dashboard.dbFailed": "Gagal koneksi",
  "dashboard.notChecked": "Belum dicek",
  "dashboard.statusOk": "OK",
  "dashboard.statusOffline": "Offline",

  // --- Daftar qari & form tambah ---
  "qari.title": "Daftar Qari",
  "qari.add": "+ Tambah Qari",
  "qari.searchPlaceholder": "Cari nama...",
  "qari.allCategories": "Semua kategori",
  "qari.apply": "Terapkan",
  "qari.backendDown": "Backend tidak dapat dihubungi — pastikan API berjalan.",
  "qari.loadFailed": "Gagal memuat daftar qari.",
  "qari.emptyTitle": "Belum ada qari terdaftar",
  "qari.emptyDesc":
    "Tambahkan qari pertama lewat tombol “Tambah Qari” di atas, lalu unggah dataset suaranya.",
  "qari.pageInfo": "Halaman {page} · total {total} qari",
  "qari.formTitle": "Tambah Qari",
  "qari.fieldName": "Nama (Latin) *",
  "qari.fieldNameArabic": "Nama Arab",
  "qari.fieldCountry": "Negara",
  "qari.fieldCategory": "Kategori *",
  "qari.fieldPhoto": "URL Foto (opsional)",
  "qari.save": "Simpan",
  "qari.saving": "Menyimpan...",
  "qari.saveFailed": "Gagal menyimpan qari.",

  // --- Kategori qari (PRD §3.2) ---
  "category.label.rawafed": "Rawafed",
  "category.label.injaz": "Injaz",
  "category.label.hub_media": "Hub Media",
  "category.label.fit": "Fit",
  "category.example.rawafed": "cth. Alaa Aqel, Ayoub Musab",
  "category.example.injaz": "cth. Abdul Basit, Abdurrahman Sudais",
  "category.example.hub_media": "cth. Muhammad Al Faqih",
  "category.example.fit": "cth. Abdul Aziz Shuraim",

  // --- Detail qari ---
  "qariDetail.back": "Kembali ke daftar qari",
  "qariDetail.statDataset": "Dataset",
  "qariDetail.statEmbedding": "Embedding",
  "qariDetail.statRegistered": "Terdaftar",
  "qariDetail.deleteBtn": "Hapus Qari",
  "qariDetail.deleteConfirm":
    "Hapus qari “{name}” beserta SEMUA dataset & datanya? Aksi ini tidak bisa dibatalkan.",

  // --- Manajemen dataset ---
  "dataset.dropTitle": "Tarik file audio ke sini, atau pilih file",
  "dataset.dropHint":
    "Format mp3, wav, m4a, flac, ogg · minimal 30 detik suara bersih · diproses async dan audio mentah dihapus setelahnya.",
  "dataset.namePlaceholder": "Nama dataset (cth. Rekaman Masjid Nabawi 2020)",
  "dataset.chooseFile": "Pilih File Audio",
  "dataset.uploading": "Mengunggah...",
  "dataset.uploadProgress": "Mengunggah file...",
  "dataset.nameRequired": "Isi nama dataset dulu sebelum upload.",
  "dataset.uploadFailed": "Upload gagal.",
  "dataset.listTitle": "Dataset",
  "dataset.emptyTitle": "Belum ada dataset",
  "dataset.emptyDesc":
    "Unggah rekaman pertama qari ini lewat dropzone di atas untuk mulai membangun profil suaranya.",
  "dataset.uploadedAt": "Diunggah {time}",
  "dataset.segments": "{count} segmen",
  "dataset.reason": "Alasan",
  "dataset.delete": "Hapus",
  "dataset.deleteConfirm": "Hapus dataset “{name}” beserta segmennya?",
  "dataset.processing": "Memproses audio...",
  "dataset.loadFailed": "Gagal memuat dataset.",

  // --- Log preprocessing ---
  "logs.title": "Log Preprocessing",
  "logs.datasetHeading": "Dataset",
  "logs.emptyTitle": "Belum ada dataset yang diunggah",
  "logs.emptyDesc":
    "Buka halaman detail seorang qari lalu unggah rekaman audio — log preprocessing tiap langkah akan tampil di sini.",
  "logs.colDataset": "Dataset",
  "logs.colQari": "Qari",
  "logs.colStatus": "Status",
  "logs.colEmbedding": "Embedding",
  "logs.colUploaded": "Diunggah",
  "logs.clickForLog": "Klik untuk lihat log",
  "logs.noLogs": "Belum ada log untuk dataset ini.",
  "logs.stepOk": "OK",
  "logs.stepFailed": "Gagal",
  "logs.loadFailed": "Gagal memuat daftar dataset.",
  "logs.detailFailed": "Gagal memuat log.",

  // --- Status dataset ---
  "status.pending": "Menunggu",
  "status.processing": "Diproses",
  "status.done": "Selesai",
  "status.failed": "Gagal",

  // --- Pemetaan kode error backend (api.md §8) ke pesan terjemahan ---
  "err.INVALID_INPUT": "Input tidak valid.",
  "err.QARI_NOT_FOUND": "Qari tidak ditemukan.",
  "err.DATASET_NOT_FOUND": "Data tidak ditemukan.",
  "err.UNSUPPORTED_AUDIO_FORMAT": "Format audio tidak didukung.",
  "err.DATASET_TOO_SHORT": "Audio terlalu pendek — minimal 30 detik suara bersih.",
  "err.DATASET_TOO_SILENT": "Audio terlalu sunyi — tidak cukup suara.",
  "err.DATASET_DUPLICATE": "Audio ini sudah pernah diunggah sebelumnya.",
  "err.UPLOAD_PROCESSING_FAILED": "Pemrosesan dataset gagal.",
  "err.RECOGNITION_AUDIO_TOO_SHORT": "Audio terlalu pendek untuk recognition.",
  "err.RECOGNITION_PROCESSING_FAILED": "Proses recognition gagal.",
  "err.RECOGNITION_JOB_NOT_FOUND": "Job recognition tidak ditemukan.",
  "err.YOUTUBE_INVALID_URL": "URL YouTube tidak valid.",
  "err.YOUTUBE_DOWNLOAD_FAILED": "Gagal mengunduh audio dari YouTube.",
  "err.AUTH_REQUIRED": "Silakan login sebagai admin.",
  "err.AUTH_INVALID_CREDENTIALS": "Username atau password salah.",
} as const;

export type TranslationKey = keyof typeof id;

const en: Record<TranslationKey, string> = {
  // --- Common ---
  "common.prev": "Previous",
  "common.next": "Next",
  "common.pageInfo": "Page {page} / {total}",
  "common.deleting": "Deleting...",
  "common.cancel": "Cancel",

  // --- Navigation & page chrome ---
  "nav.recognition": "Recognition",
  "nav.history": "History",
  "nav.dashboard": "Dashboard",
  "nav.qari": "Qaris",
  "nav.logs": "Logs",
  "nav.login": "Sign in",
  "nav.logout": "Sign out",
  "nav.loggedInAs": "Signed in as {user}",
  "nav.mainAria": "Main navigation",
  "nav.mobileAria": "Mobile navigation",
  "nav.openMenu": "Open navigation menu",
  "nav.closeMenu": "Close navigation menu",
  "footer.credit": "© nzrfzr",
  "language.aria": "Choose language",
  "theme.toDark": "Switch to dark mode",
  "theme.toLight": "Switch to light mode",

  // --- Appearance settings (admin, decision D37) ---
  "settings.title": "Appearance",
  "settings.logoMode": "Logo Mode",
  "settings.logoText": "Text only",
  "settings.logoTextLogo": "Text + logo",
  "settings.logoLogo": "Logo only",
  "settings.saveFailed": "Failed to save appearance settings.",

  // --- Home = recognition (user-facing dashboard) ---
  "home.title": "Recognition",

  // --- Recognition studio ---
  "studio.tabMicrophone": "Microphone",
  "studio.tabYouTube": "YouTube",
  "studio.micTitle": "Record from Microphone",
  "studio.micDesc": "Record 15–20 seconds of a qari's voice; the result appears automatically.",
  "studio.recordingNote": "Recording... stops automatically at {seconds} seconds.",
  "studio.secondsShort": "s",
  "studio.stopAnalyze": "Stop & Analyze",
  "studio.analyzing": "Analyzing recording...",
  "studio.startRecordAria": "Start recording",
  "studio.clickToRecord": "Click to start recording.",
  "studio.tooShort": "Recording too short — record at least 5 seconds (15–20 recommended).",
  "studio.micDenied": "Microphone unavailable — check the microphone permission in your browser.",
  "studio.recognitionFailed": "Recognition failed.",
  "studio.youtubeTitle": "From a YouTube Link",
  "studio.youtubeDesc":
    "Paste a video URL; the audio is downloaded then analyzed. Long videos (>10 minutes) are sampled to keep processing fast.",
  "studio.analyzeBtn": "Analyze",
  "studio.starting": "Starting...",
  "studio.startFailed": "Failed to start recognition.",
  "studio.jobFailed": "Recognition process failed.",
  "studio.jobStatusFailed": "Failed to load job status.",
  "studio.stageDownload": "Downloading audio...",
  "studio.stageAnalyze": "Analyzing...",

  // --- Recognition result ---
  "result.identified": "Qari identified",
  "result.notFoundTitle": "Voice not found in the dataset.",
  "result.notFoundDesc":
    "Highest confidence {confidence}% ({label}). Try re-recording with clearer audio, or add a new qari dataset.",
  "result.top5": "Top-5 Candidates",
  "result.rank": "Rank",
  "result.qariName": "Qari Name",
  "result.category": "Category",
  "result.finalScore": "Final Score",
  "result.matchedSegments": "Matched Segments",
  "result.model": "Model",

  // --- Confidence labels ---
  "confidence.high": "Very confident",
  "confidence.medium": "Likely",
  "confidence.none": "No match found",

  // --- History ---
  "history.title": "Recognition History",
  "history.modeLabel": "Mode",
  "history.modeAll": "All",
  "history.modeMicrophone": "Microphone",
  "history.dateFrom": "From date",
  "history.dateTo": "To date",
  "history.results": "Results",
  "history.emptyTitle": "No recognition history yet",
  "history.emptyDesc":
    "Start identifying qari voices from the Recognition page — results will be recorded here.",
  "history.colTime": "Time",
  "history.colMode": "Mode",
  "history.colResult": "Result",
  "history.colConfidence": "Confidence",
  "history.notFound": "Not found",
  "history.loadFailed": "Failed to load history.",

  // --- Admin login ---
  "login.title": "Admin Sign In",
  "login.username": "Username",
  "login.password": "Password",
  "login.submit": "Sign in",
  "login.submitting": "Checking...",
  "login.failed": "Sign-in failed.",
  "gate.checking": "Checking admin session...",

  // --- Admin dashboard ---
  "dashboard.title": "SawtQari Dashboard",
  "dashboard.statsLogin": "Statistics are only available to admins —",
  "dashboard.statsLoginLink": "sign in here",
  "dashboard.statsLoginNote": "Recognition tools & history remain available without signing in.",
  "dashboard.statsUnavailable": "Statistics unavailable.",
  "dashboard.statTotalQari": "Total Qaris",
  "dashboard.statTotalDataset": "Total Datasets",
  "dashboard.statTotalEmbedding": "Total Embeddings",
  "dashboard.statTotalRecognition": "Total Recognitions",
  "dashboard.statProcessing": "Processing",
  "dashboard.processingNote": "{count} dataset(s) are being processed — see progress on the",
  "dashboard.viewLogs": "Preprocessing Logs",
  "dashboard.healthApi": "Backend API",
  "dashboard.healthDb": "Database (PostgreSQL)",
  "dashboard.apiOkDetail": "Connected — /health OK",
  "dashboard.apiDown": "Backend unreachable.",
  "dashboard.dbConnected": "Connected",
  "dashboard.dbFailed": "Connection failed",
  "dashboard.notChecked": "Not checked yet",
  "dashboard.statusOk": "OK",
  "dashboard.statusOffline": "Offline",

  // --- Qari list & add form ---
  "qari.title": "Qari List",
  "qari.add": "+ Add Qari",
  "qari.searchPlaceholder": "Search by name...",
  "qari.allCategories": "All categories",
  "qari.apply": "Apply",
  "qari.backendDown": "Backend unreachable — make sure the API is running.",
  "qari.loadFailed": "Failed to load the qari list.",
  "qari.emptyTitle": "No qaris registered yet",
  "qari.emptyDesc":
    "Add your first qari with the “Add Qari” button above, then upload their voice datasets.",
  "qari.pageInfo": "Page {page} · {total} qaris in total",
  "qari.formTitle": "Add Qari",
  "qari.fieldName": "Name (Latin) *",
  "qari.fieldNameArabic": "Arabic Name",
  "qari.fieldCountry": "Country",
  "qari.fieldCategory": "Category *",
  "qari.fieldPhoto": "Photo URL (optional)",
  "qari.save": "Save",
  "qari.saving": "Saving...",
  "qari.saveFailed": "Failed to save qari.",

  // --- Qari categories (PRD §3.2) ---
  "category.label.rawafed": "Rawafed",
  "category.label.injaz": "Injaz",
  "category.label.hub_media": "Hub Media",
  "category.label.fit": "Fit",
  "category.example.rawafed": "e.g. Alaa Aqel, Ayoub Musab",
  "category.example.injaz": "e.g. Abdul Basit, Abdurrahman Sudais",
  "category.example.hub_media": "e.g. Muhammad Al Faqih",
  "category.example.fit": "e.g. Abdul Aziz Shuraim",

  // --- Qari detail ---
  "qariDetail.back": "Back to qari list",
  "qariDetail.statDataset": "Datasets",
  "qariDetail.statEmbedding": "Embeddings",
  "qariDetail.statRegistered": "Registered",
  "qariDetail.deleteBtn": "Delete Qari",
  "qariDetail.deleteConfirm":
    "Delete qari “{name}” along with ALL datasets & data? This cannot be undone.",

  // --- Dataset management ---
  "dataset.dropTitle": "Drag an audio file here, or choose a file",
  "dataset.dropHint":
    "Formats mp3, wav, m4a, flac, ogg · at least 30 seconds of clean voice · processed asynchronously and the raw audio is removed afterwards.",
  "dataset.namePlaceholder": "Dataset name (e.g. Masjid Nabawi Recording 2020)",
  "dataset.chooseFile": "Choose Audio File",
  "dataset.uploading": "Uploading...",
  "dataset.uploadProgress": "Uploading file...",
  "dataset.nameRequired": "Enter a dataset name before uploading.",
  "dataset.uploadFailed": "Upload failed.",
  "dataset.listTitle": "Datasets",
  "dataset.emptyTitle": "No datasets yet",
  "dataset.emptyDesc":
    "Upload this qari's first recording via the dropzone above to start building their voice profile.",
  "dataset.uploadedAt": "Uploaded {time}",
  "dataset.segments": "{count} segments",
  "dataset.reason": "Reason",
  "dataset.delete": "Delete",
  "dataset.deleteConfirm": "Delete dataset “{name}” along with its segments?",
  "dataset.processing": "Processing audio...",
  "dataset.loadFailed": "Failed to load datasets.",

  // --- Preprocessing logs ---
  "logs.title": "Preprocessing Logs",
  "logs.datasetHeading": "Datasets",
  "logs.emptyTitle": "No datasets uploaded yet",
  "logs.emptyDesc":
    "Open a qari's detail page and upload an audio recording — per-step preprocessing logs will appear here.",
  "logs.colDataset": "Dataset",
  "logs.colQari": "Qari",
  "logs.colStatus": "Status",
  "logs.colEmbedding": "Embeddings",
  "logs.colUploaded": "Uploaded",
  "logs.clickForLog": "Click to view logs",
  "logs.noLogs": "No logs for this dataset yet.",
  "logs.stepOk": "OK",
  "logs.stepFailed": "Failed",
  "logs.loadFailed": "Failed to load the dataset list.",
  "logs.detailFailed": "Failed to load logs.",

  // --- Dataset status ---
  "status.pending": "Pending",
  "status.processing": "Processing",
  "status.done": "Done",
  "status.failed": "Failed",

  // --- Backend error codes (api.md §8) mapped to translated messages ---
  "err.INVALID_INPUT": "Invalid input.",
  "err.QARI_NOT_FOUND": "Qari not found.",
  "err.DATASET_NOT_FOUND": "Data not found.",
  "err.UNSUPPORTED_AUDIO_FORMAT": "Unsupported audio format.",
  "err.DATASET_TOO_SHORT": "Audio too short — at least 30 seconds of clean voice.",
  "err.DATASET_TOO_SILENT": "Audio too silent — not enough speech.",
  "err.DATASET_DUPLICATE": "This audio has already been uploaded before.",
  "err.UPLOAD_PROCESSING_FAILED": "Dataset processing failed.",
  "err.RECOGNITION_AUDIO_TOO_SHORT": "Audio too short for recognition.",
  "err.RECOGNITION_PROCESSING_FAILED": "Recognition process failed.",
  "err.RECOGNITION_JOB_NOT_FOUND": "Recognition job not found.",
  "err.YOUTUBE_INVALID_URL": "Invalid YouTube URL.",
  "err.YOUTUBE_DOWNLOAD_FAILED": "Failed to download audio from YouTube.",
  "err.AUTH_REQUIRED": "Please sign in as admin.",
  "err.AUTH_INVALID_CREDENTIALS": "Incorrect username or password.",
};

const ar: Record<TranslationKey, string> = {
  // --- عام ---
  "common.prev": "السابق",
  "common.next": "التالي",
  "common.pageInfo": "صفحة {page} / {total}",
  "common.deleting": "جارٍ الحذف...",
  "common.cancel": "إلغاء",

  // --- التنقل وإطار الصفحة ---
  "nav.recognition": "التعرف",
  "nav.history": "السجل",
  "nav.dashboard": "لوحة التحكم",
  "nav.qari": "القراء",
  "nav.logs": "السجلات",
  "nav.login": "تسجيل الدخول",
  "nav.logout": "خروج",
  "nav.loggedInAs": "مسجَّل الدخول باسم {user}",
  "nav.mainAria": "التنقل الرئيسي",
  "nav.mobileAria": "تنقل الجوال",
  "nav.openMenu": "فتح قائمة التنقل",
  "nav.closeMenu": "إغلاق قائمة التنقل",
  "footer.credit": "© nzrfzr",
  "language.aria": "اختيار اللغة",
  "theme.toDark": "تفعيل الوضع الداكن",
  "theme.toLight": "تفعيل الوضع الفاتح",

  // --- إعدادات المظهر (المسؤول، القرار D37) ---
  "settings.title": "المظهر",
  "settings.logoMode": "وضع الشعار",
  "settings.logoText": "نص فقط",
  "settings.logoTextLogo": "نص + شعار",
  "settings.logoLogo": "شعار فقط",
  "settings.saveFailed": "تعذّر حفظ إعدادات المظهر.",

  // --- الرئيسية = التعرف (لوحة المستخدم) ---
  "home.title": "التعرف على القارئ",

  // --- استوديو التعرف ---
  "studio.tabMicrophone": "الميكروفون",
  "studio.tabYouTube": "YouTube",
  "studio.micTitle": "التسجيل من الميكروفون",
  "studio.micDesc": "سجّل 15–20 ثانية من صوت القارئ، ثم تظهر نتيجة التعرف تلقائيًا.",
  "studio.recordingNote": "جارٍ التسجيل... يتوقف تلقائيًا بعد {seconds} ثانية.",
  "studio.secondsShort": "ث",
  "studio.stopAnalyze": "إنهاء وتحليل",
  "studio.analyzing": "جارٍ تحليل التسجيل...",
  "studio.startRecordAria": "بدء التسجيل",
  "studio.clickToRecord": "انقر لبدء التسجيل.",
  "studio.tooShort": "التسجيل قصير جدًا — سجّل 5 ثوانٍ على الأقل (ويُفضَّل 15–20 ثانية).",
  "studio.micDenied": "تعذّر الوصول إلى الميكروفون — تحقّق من أذونات الميكروفون في المتصفح.",
  "studio.recognitionFailed": "فشل التعرف.",
  "studio.youtubeTitle": "من رابط YouTube",
  "studio.youtubeDesc":
    "ألصق رابط الفيديو؛ يُنزَّل الصوت ثم يُحلَّل. الفيديو الطويل (أكثر من 10 دقائق) تُؤخذ منه عينة فقط لسرعة المعالجة.",
  "studio.analyzeBtn": "تحليل",
  "studio.starting": "جارٍ البدء...",
  "studio.startFailed": "تعذّر بدء التعرف.",
  "studio.jobFailed": "فشلت عملية التعرف.",
  "studio.jobStatusFailed": "تعذّر تحميل حالة المهمة.",
  "studio.stageDownload": "جارٍ تنزيل الصوت...",
  "studio.stageAnalyze": "جارٍ التحليل...",

  // --- نتيجة التعرف ---
  "result.identified": "تم التعرف على القارئ",
  "result.notFoundTitle": "لم يُعثر على الصوت في مجموعة البيانات.",
  "result.notFoundDesc":
    "أعلى نسبة ثقة {confidence}% ({label}). جرّب تسجيلًا أوضح، أو أضف بيانات قارئ جديد.",
  "result.top5": "أفضل 5 مرشحين",
  "result.rank": "الترتيب",
  "result.qariName": "اسم القارئ",
  "result.category": "الفئة",
  "result.finalScore": "النتيجة النهائية",
  "result.matchedSegments": "المقاطع المتطابقة",
  "result.model": "النموذج",

  // --- مستويات الثقة ---
  "confidence.high": "واثق جدًا",
  "confidence.medium": "مرجَّح",
  "confidence.none": "لا يوجد تطابق",

  // --- السجل ---
  "history.title": "سجل التعرف",
  "history.modeLabel": "الوضع",
  "history.modeAll": "الكل",
  "history.modeMicrophone": "الميكروفون",
  "history.dateFrom": "من تاريخ",
  "history.dateTo": "إلى تاريخ",
  "history.results": "النتائج",
  "history.emptyTitle": "لا يوجد سجل تعرف بعد",
  "history.emptyDesc": "ابدأ التعرف على أصوات القراء من صفحة التعرف — ستُسجَّل النتائج هنا.",
  "history.colTime": "الوقت",
  "history.colMode": "الوضع",
  "history.colResult": "النتيجة",
  "history.colConfidence": "الثقة",
  "history.notFound": "لم يُعثر عليه",
  "history.loadFailed": "تعذّر تحميل السجل.",

  // --- دخول المسؤول ---
  "login.title": "دخول المسؤول",
  "login.username": "اسم المستخدم",
  "login.password": "كلمة المرور",
  "login.submit": "دخول",
  "login.submitting": "جارٍ التحقق...",
  "login.failed": "فشل تسجيل الدخول.",
  "gate.checking": "جارٍ التحقق من جلسة المسؤول...",

  // --- لوحة تحكم المسؤول ---
  "dashboard.title": "لوحة تحكم صوت القارئ",
  "dashboard.statsLogin": "الإحصاءات متاحة للمسؤول فقط —",
  "dashboard.statsLoginLink": "سجّل الدخول هنا",
  "dashboard.statsLoginNote": "أدوات التعرف والسجل متاحة دون تسجيل الدخول.",
  "dashboard.statsUnavailable": "الإحصاءات غير متاحة.",
  "dashboard.statTotalQari": "إجمالي القراء",
  "dashboard.statTotalDataset": "إجمالي مجموعات البيانات",
  "dashboard.statTotalEmbedding": "إجمالي التضمينات",
  "dashboard.statTotalRecognition": "إجمالي عمليات التعرف",
  "dashboard.statProcessing": "قيد المعالجة",
  "dashboard.processingNote": "هناك {count} من مجموعات البيانات قيد المعالجة — تابع التقدم في صفحة",
  "dashboard.viewLogs": "سجلات المعالجة",
  "dashboard.healthApi": "واجهة API",
  "dashboard.healthDb": "قاعدة البيانات (PostgreSQL)",
  "dashboard.apiOkDetail": "متصل — /health OK",
  "dashboard.apiDown": "تعذّر الاتصال بالخادم الخلفي.",
  "dashboard.dbConnected": "متصل",
  "dashboard.dbFailed": "فشل الاتصال",
  "dashboard.notChecked": "لم يُفحص بعد",
  "dashboard.statusOk": "يعمل",
  "dashboard.statusOffline": "غير متصل",

  // --- قائمة القراء ونموذج الإضافة ---
  "qari.title": "قائمة القراء",
  "qari.add": "+ إضافة قارئ",
  "qari.searchPlaceholder": "ابحث بالاسم...",
  "qari.allCategories": "جميع الفئات",
  "qari.apply": "تطبيق",
  "qari.backendDown": "تعذّر الاتصال بالخادم — تأكد من تشغيل API.",
  "qari.loadFailed": "تعذّر تحميل قائمة القراء.",
  "qari.emptyTitle": "لا يوجد قراء مسجلون بعد",
  "qari.emptyDesc": "أضف أول قارئ عبر زر «إضافة قارئ» أعلاه، ثم ارفع بيانات صوته.",
  "qari.pageInfo": "صفحة {page} · إجمالي {total} قارئ",
  "qari.formTitle": "إضافة قارئ",
  "qari.fieldName": "الاسم (باللاتينية) *",
  "qari.fieldNameArabic": "الاسم بالعربية",
  "qari.fieldCountry": "الدولة",
  "qari.fieldCategory": "الفئة *",
  "qari.fieldPhoto": "رابط الصورة (اختياري)",
  "qari.save": "حفظ",
  "qari.saving": "جارٍ الحفظ...",
  "qari.saveFailed": "تعذّر حفظ القارئ.",

  // --- فئات القراء (PRD §3.2) ---
  "category.label.rawafed": "روافد",
  "category.label.injaz": "إنجاز",
  "category.label.hub_media": "Hub Media",
  "category.label.fit": "Fit",
  "category.example.rawafed": "مثال: علاء عقل، أيوب مصعب",
  "category.example.injaz": "مثال: عبد الباسط، عبد الرحمن السديس",
  "category.example.hub_media": "مثال: محمد الفقيه",
  "category.example.fit": "مثال: عبد العزيز الصرائم",

  // --- تفاصيل القارئ ---
  "qariDetail.back": "العودة إلى قائمة القراء",
  "qariDetail.statDataset": "مجموعات البيانات",
  "qariDetail.statEmbedding": "التضمينات",
  "qariDetail.statRegistered": "تاريخ التسجيل",
  "qariDetail.deleteBtn": "حذف القارئ",
  "qariDetail.deleteConfirm":
    "حذف القارئ «{name}» مع جميع بياناته ومجموعاته؟ لا يمكن التراجع عن هذا الإجراء.",

  // --- إدارة مجموعات البيانات ---
  "dataset.dropTitle": "اسحب ملف الصوت إلى هنا، أو اختر ملفًا",
  "dataset.dropHint":
    "الصيغ mp3 وwav وm4a وflac وogg · 30 ثانية على الأقل من صوت صافٍ · تُعالَج بشكل غير متزامن ويُحذف الصوت الخام بعدها.",
  "dataset.namePlaceholder": "اسم مجموعة البيانات (مثال: تسجيل المسجد النبوي 2020)",
  "dataset.chooseFile": "اختيار ملف صوتي",
  "dataset.uploading": "جارٍ الرفع...",
  "dataset.uploadProgress": "جارٍ رفع الملف...",
  "dataset.nameRequired": "أدخل اسم مجموعة البيانات قبل الرفع.",
  "dataset.uploadFailed": "فشل الرفع.",
  "dataset.listTitle": "مجموعات البيانات",
  "dataset.emptyTitle": "لا توجد مجموعات بيانات بعد",
  "dataset.emptyDesc":
    "ارفع أول تسجيل لهذا القارئ عبر منطقة الرفع أعلاه لبدء بناء بصمته الصوتية.",
  "dataset.uploadedAt": "رُفع في {time}",
  "dataset.segments": "{count} مقطعًا",
  "dataset.reason": "السبب",
  "dataset.delete": "حذف",
  "dataset.deleteConfirm": "حذف مجموعة البيانات «{name}» مع مقاطعها؟",
  "dataset.processing": "جارٍ معالجة الصوت...",
  "dataset.loadFailed": "تعذّر تحميل مجموعات البيانات.",

  // --- سجلات المعالجة ---
  "logs.title": "سجلات المعالجة",
  "logs.datasetHeading": "مجموعات البيانات",
  "logs.emptyTitle": "لا توجد مجموعات بيانات مرفوعة بعد",
  "logs.emptyDesc":
    "افتح صفحة تفاصيل أحد القراء وارفع تسجيلًا صوتيًا — ستظهر سجلات المعالجة لكل خطوة هنا.",
  "logs.colDataset": "مجموعة البيانات",
  "logs.colQari": "القارئ",
  "logs.colStatus": "الحالة",
  "logs.colEmbedding": "التضمينات",
  "logs.colUploaded": "تاريخ الرفع",
  "logs.clickForLog": "انقر لعرض السجل",
  "logs.noLogs": "لا توجد سجلات لهذه المجموعة بعد.",
  "logs.stepOk": "نجح",
  "logs.stepFailed": "فشل",
  "logs.loadFailed": "تعذّر تحميل قائمة مجموعات البيانات.",
  "logs.detailFailed": "تعذّر تحميل السجلات.",

  // --- حالة مجموعة البيانات ---
  "status.pending": "بالانتظار",
  "status.processing": "قيد المعالجة",
  "status.done": "مكتمل",
  "status.failed": "فشل",

  // --- رموز أخطاء الخادم (api.md §8) مع رسائل مترجمة ---
  "err.INVALID_INPUT": "الإدخال غير صالح.",
  "err.QARI_NOT_FOUND": "القارئ غير موجود.",
  "err.DATASET_NOT_FOUND": "البيانات غير موجودة.",
  "err.UNSUPPORTED_AUDIO_FORMAT": "صيغة الصوت غير مدعومة.",
  "err.DATASET_TOO_SHORT": "الصوت قصير جدًا — 30 ثانية على الأقل من صوت صافٍ.",
  "err.DATASET_TOO_SILENT": "الصوت منخفض جدًا — لا يوجد كلام كافٍ.",
  "err.DATASET_DUPLICATE": "هذا الصوت مرفوع سابقًا.",
  "err.UPLOAD_PROCESSING_FAILED": "فشلت معالجة مجموعة البيانات.",
  "err.RECOGNITION_AUDIO_TOO_SHORT": "الصوت قصير جدًا للتعرف.",
  "err.RECOGNITION_PROCESSING_FAILED": "فشلت عملية التعرف.",
  "err.RECOGNITION_JOB_NOT_FOUND": "المهمة غير موجودة.",
  "err.YOUTUBE_INVALID_URL": "رابط YouTube غير صالح.",
  "err.YOUTUBE_DOWNLOAD_FAILED": "تعذّر تنزيل الصوت من YouTube.",
  "err.AUTH_REQUIRED": "يرجى تسجيل الدخول كمسؤول.",
  "err.AUTH_INVALID_CREDENTIALS": "اسم المستخدم أو كلمة المرور غير صحيحة.",
};

/** Kamus lengkap ketiga bahasa — index pertama adalah kode bahasa. */
export const STRINGS: Record<Lang, Record<TranslationKey, string>> = { id, en, ar };
