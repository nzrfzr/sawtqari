import type {
  ApiErrorBody,
  Dataset,
  DatasetCreated,
  HealthResponse,
  Paginated,
  Qari,
  QariDetail,
  UploadLog,
} from "@/types";

// Server (SSR, antar-container Docker) memakai INTERNAL_API_URL;
// browser memakai NEXT_PUBLIC_API_URL (di-inline saat build).
function apiBase(): string {
  if (typeof window === "undefined") {
    return process.env.INTERNAL_API_URL ?? "http://localhost:8000/api";
  }
  return process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000/api";
}

export class ApiClientError extends Error {
  constructor(
    public readonly status: number,
    public readonly code: string,
    message: string,
  ) {
    super(message);
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${apiBase()}${path}`, { cache: "no-store", ...init });
  if (!res.ok) {
    let message = `HTTP ${res.status}`;
    let code = "UNKNOWN";
    try {
      const body = (await res.json()) as ApiErrorBody;
      message = body.error?.message ?? message;
      code = body.error?.code ?? code;
    } catch {
      // body bukan JSON — pakai pesan default
    }
    throw new ApiClientError(res.status, code, message);
  }
  if (res.status === 204) return undefined as T;
  return (await res.json()) as T;
}

// --- Health ---
export async function getHealth(): Promise<HealthResponse> {
  return request<HealthResponse>("/health");
}

// --- Qari ---
export interface ListQariParams {
  search?: string;
  category?: string;
  page?: number;
  page_size?: number;
}

export async function listQari(params: ListQariParams = {}): Promise<Paginated<Qari>> {
  const query = new URLSearchParams();
  if (params.search) query.set("search", params.search);
  if (params.category) query.set("category", params.category);
  if (params.page) query.set("page", String(params.page));
  if (params.page_size) query.set("page_size", String(params.page_size));
  const suffix = query.toString() ? `?${query.toString()}` : "";
  return request<Paginated<Qari>>(`/qari${suffix}`);
}

export async function getQari(id: string): Promise<QariDetail> {
  return request<QariDetail>(`/qari/${id}`);
}

export interface QariInput {
  name: string;
  name_arabic?: string;
  country?: string;
  category: string;
  photo_url?: string;
}

export async function createQari(input: QariInput): Promise<Qari> {
  return request<Qari>("/qari", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(input),
  });
}

export async function deleteQari(id: string): Promise<void> {
  return request<void>(`/qari/${id}`, { method: "DELETE" });
}

// --- Dataset ---
export async function listDatasets(qariId: string): Promise<Dataset[]> {
  const res = await request<{ items: Dataset[] }>(`/qari/${qariId}/datasets`);
  return res.items;
}

export async function getDataset(id: string): Promise<Dataset> {
  return request<Dataset>(`/datasets/${id}`);
}

export async function uploadDataset(
  qariId: string,
  file: File,
  name: string,
): Promise<DatasetCreated> {
  const form = new FormData();
  form.set("file", file);
  form.set("name", name);
  return request<DatasetCreated>(`/qari/${qariId}/datasets`, { method: "POST", body: form });
}

export async function deleteDataset(id: string): Promise<void> {
  return request<void>(`/datasets/${id}`, { method: "DELETE" });
}

export async function getDatasetLogs(id: string): Promise<UploadLog[]> {
  const res = await request<{ items: UploadLog[] }>(`/datasets/${id}/logs`);
  return res.items;
}
