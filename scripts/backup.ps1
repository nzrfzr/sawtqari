# backup.ps1 - Backup sederhana SawtQari (Fase 6, planning.md).
#
# Apa yang di-backup (semua ke satu folder ber-timestamp):
#   1. postgres_dump.dump  - dump lengkap PostgreSQL (format custom, pg_restore).
#   2. faiss_index.tar.gz  - volume index FAISS (per model_version).
#   3. audio_store.tar.gz  - volume arsip audio Opus (untuk re-embed, decision D20).
#   4. METADATA.txt        - waktu backup + info mesin.
# Volume `model_cache` TIDAK ikut - weights bisa diunduh ulang otomatis.
#
# Prasyarat: stack `docker compose up -d` hidup (DB konsisten saat dump).
# Untuk hasil paling aman, hentikan dulu writer: `docker compose stop backend`.
#
# Cara pakai:
#   .\scripts\backup.ps1                 # hasil di .\backups\<timestamp>\
#   .\scripts\backup.ps1 D:\Backup\Tujuan
#
# RESTORE (dari folder backup):
#   docker compose down
#   # 1. Database: nyalakan postgres dulu, lalu restore dump
#   docker compose up -d postgres
#   docker compose exec -T postgres pg_restore -U sawtqari -d sawtqari --clean --if-exists < postgres_dump.dump
#   # 2. Volume FAISS & audio: ekstrak tar ke volume (via container alpine)
#   docker run --rm -v sawtqari_faiss_index:/dst -v ${PWD}:/src alpine `
#     sh -c "cd /dst && tar xzf /src/faiss_index.tar.gz"
#   docker run --rm -v sawtqari_audio_store:/dst -v ${PWD}:/src alpine `
#     sh -c "cd /dst && tar xzf /src/audio_store.tar.gz"
#   docker compose up -d
param(
    [string]$Tujuan = ""
)

$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..")  # root repo

# --- Folder tujuan -----------------------------------------------------------
if (-not $Tujuan) {
    $Tujuan = Join-Path "backups" (Get-Date -Format "yyyy-MM-dd_HH-mm-ss")
}
New-Item -ItemType Directory -Force -Path $Tujuan | Out-Null
$Tujuan = (Resolve-Path $Tujuan).Path
Write-Host "Backup ke: $Tujuan"

# --- Baca kredensial DB dari .env (fallback ke default docker-compose.yml) ----
$envVars = @{ POSTGRES_USER = "sawtqari"; POSTGRES_PASSWORD = "sawtqari_dev"; POSTGRES_DB = "sawtqari" }
if (Test-Path ".env") {
    Get-Content ".env" | ForEach-Object {
        if ($_ -match "^\s*(POSTGRES_USER|POSTGRES_PASSWORD|POSTGRES_DB)\s*=\s*(.+)$") {
            $envVars[$Matches[1]] = $Matches[2].Trim()
        }
    }
}

# --- 1. Dump PostgreSQL -------------------------------------------------------
# Lewat cmd /c agar byte biner dump tidak rusak oleh pipeline encoding PowerShell.
Write-Host "[1/4] Dump PostgreSQL..."
$dumpPath = Join-Path $Tujuan "postgres_dump.dump"
cmd /c "docker compose exec -T postgres pg_dump -U $($envVars.POSTGRES_USER) -d $($envVars.POSTGRES_DB) -Fc > `"$dumpPath`" 2>NUL"
if ($LASTEXITCODE -ne 0) { throw "pg_dump gagal (exit $LASTEXITCODE)" }
if ((Get-Item $dumpPath).Length -eq 0) { throw "Hasil dump kosong - periksa kredensial POSTGRES_* di .env" }

# --- 2 & 3. Tar volume FAISS + arsip audio -------------------------------------
function Backup-Volume([string]$Akhiran, [string]$NamaFile) {
    $nama = docker volume ls --format "{{.Name}}" | Where-Object { $_ -like "*$Akhiran" } | Select-Object -First 1
    if (-not $nama) { throw "Volume dengan akhiran '$Akhiran' tidak ditemukan - stack belum pernah dijalankan?" }
    Write-Host "    Volume $nama -> $NamaFile"
    docker run --rm -v "${nama}:/src" -v "${Tujuan}:/dst" alpine tar czf "/dst/$NamaFile" -C /src .
    if ($LASTEXITCODE -ne 0) { throw "Tar volume $nama gagal (exit $LASTEXITCODE)" }
}

Write-Host "[2/4] Backup volume FAISS index..."
Backup-Volume "_faiss_index" "faiss_index.tar.gz"

Write-Host "[3/4] Backup volume arsip audio Opus..."
Backup-Volume "_audio_store" "audio_store.tar.gz"

# --- 4. Metadata ----------------------------------------------------------------
Write-Host "[4/4] Tulis metadata..."
$gitCommit = (git rev-parse --short HEAD 2>$null)
$meta = @(
    "SawtQari backup",
    "Waktu        : $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss zzz')",
    "Komputer     : $env:COMPUTERNAME",
    "Git commit   : $gitCommit",
    "Isi          : postgres_dump.dump, faiss_index.tar.gz, audio_store.tar.gz",
    "Cara restore : lihat komentar di bagian atas scripts/backup.ps1"
)
$meta | Set-Content -Path (Join-Path $Tujuan "METADATA.txt")

Write-Host ""
Write-Host "Selesai. Hasil backup:"
Get-ChildItem $Tujuan | ForEach-Object { Write-Host ("  {0,-24} {1,10:N0} bytes" -f $_.Name, $_.Length) }
