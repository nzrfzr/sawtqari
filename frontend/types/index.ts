/** Tipe data API — sinkron dengan backend schema (agent.md §3). Jangan pakai `any`. */

export interface HealthResponse {
  status: string;
  database: string;
}

/** Status sesi admin — GET /api/auth/me (keputusan O2/D32). */
export interface AuthStatus {
  authenticated: boolean;
  username: string | null;
}

/** Mode tampilan brand di header (keputusan D37). */
export type LogoDisplayMode = "text" | "text_logo" | "logo";

/** Config aplikasi — GET /api/config (api.md §7). */
export interface AppConfigResponse {
  confidence_threshold_high: number;
  confidence_threshold_medium: number;
  active_model_version: string;
  youtube_sampling_duration_seconds: number;
  logo_display_mode: LogoDisplayMode;
}

export const QARI_CATEGORIES = ["rawafed", "injaz", "hub_media", "fit"] as const;
export type QariCategory = (typeof QARI_CATEGORIES)[number];

export interface Qari {
  id: string;
  name: string;
  name_arabic: string | null;
  country: string | null;
  category: QariCategory;
  photo_url: string | null;
}

export interface QariDetail extends Qari {
  created_at: string;
  updated_at: string;
  dataset_count: number;
  embedding_count: number;
}

export interface Paginated<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
}

export type DatasetStatus = "pending" | "processing" | "done" | "failed";

export interface Dataset {
  id: string;
  qari_id: string;
  name: string;
  status: DatasetStatus;
  segment_count: number;
  uploaded_at: string;
  processed_at: string | null;
  failure_reason: string | null;
}

export interface DatasetCreated {
  id: string;
  status: DatasetStatus;
}

export interface UploadLog {
  id: string;
  step: string;
  status: "success" | "failed";
  message: string | null;
  logged_at: string;
}

/** Envelope error sesuai api.md §8. */
export interface ApiErrorBody {
  error: { code: string; message: string };
}

// --- Recognition (Fase 3, api.md §4 & §5) ---

export type RecognitionModeType = "microphone" | "youtube";

export interface RecognitionMainResult {
  qari_id: string | null;
  name: string | null;
  category: QariCategory | null;
  confidence: number;
  confidence_label: string;
}

/** Satu baris Top-5 kandidat — format PRD §7. */
export interface RecognitionCandidate {
  rank: number;
  qari_id: string;
  name: string;
  category: QariCategory;
  score: number;
  matched_segments: string; // misal "8/10"
}

export interface RecognitionResponse {
  result: RecognitionMainResult;
  top5: RecognitionCandidate[];
  model_version: string;
  history_id: string;
}

export type YouTubeJobState = "downloading" | "analyzing" | "done" | "failed";

export interface YouTubeJob {
  job_id: string;
  status: YouTubeJobState;
  progress_stage: string | null;
  error: string | null;
  result: RecognitionResponse | null;
}

// --- Dashboard & Riwayat (Fase 4, api.md §5 & §6) ---

export interface DashboardSummary {
  total_qari: number;
  total_dataset: number;
  total_embedding: number;
  total_recognition: number;
  datasets_processing: number;
}

export interface HistoryItem {
  id: string;
  mode: RecognitionModeType;
  result_name: string | null;
  confidence: number;
  confidence_label: string;
  created_at: string;
}

export interface HistoryList {
  items: HistoryItem[];
  total: number;
  page: number;
  page_size: number;
}

/** Baris daftar dataset lintas qari untuk halaman log preprocessing. */
export interface DatasetSummary {
  id: string;
  qari_id: string;
  qari_name: string;
  name: string;
  status: DatasetStatus;
  segment_count: number;
  uploaded_at: string;
  processed_at: string | null;
}

export interface DatasetSummaryList {
  items: DatasetSummary[];
  total: number;
  page: number;
  page_size: number;
}
