import type { HealthResponse } from "@/types";

// URL untuk fetch dari server (antar-container Docker); client memakai NEXT_PUBLIC_API_URL.
const SERVER_API_URL = process.env.INTERNAL_API_URL ?? "http://localhost:8000/api";

export async function getHealth(): Promise<HealthResponse> {
  const res = await fetch(`${SERVER_API_URL}/health`, { cache: "no-store" });
  if (!res.ok) {
    throw new Error(`Health check gagal dengan status ${res.status}`);
  }
  return (await res.json()) as HealthResponse;
}
