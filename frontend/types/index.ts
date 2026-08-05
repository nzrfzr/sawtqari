/** Tipe data API — sinkron dengan backend schema (agent.md §3). Jangan pakai `any`. */

export interface HealthResponse {
  status: string;
  database: string;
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
