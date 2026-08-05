/** Tipe data API — sinkron dengan backend schema (agent.md §3). Jangan pakai `any`. */

export interface HealthResponse {
  status: string;
  database: string;
}
