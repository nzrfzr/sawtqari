/**
 * Badge confidence berwarna — design.md §5.
 * Selalu menampilkan teks persentase eksplisit (aksesibilitas §7), dan level
 * warna ditentukan dari `confidence_label` yang dihitung backend berdasarkan
 * threshold `app_config` (agent.md §5.4 — tanpa hardcode threshold di FE).
 */
export type ConfidenceLevel = "high" | "mid" | "low";

const LEVEL_CLASS: Record<ConfidenceLevel, string> = {
  high: "bg-conf-high-soft text-conf-high",
  mid: "bg-conf-mid-soft text-conf-mid",
  low: "bg-conf-low-soft text-conf-low",
};

/** Petakan label baku backend (services/recognition.confidence_label) ke level. */
export function levelFromLabel(label: string): ConfidenceLevel {
  if (label.includes("Sangat")) return "high";
  if (label.includes("Kemungkinan")) return "mid";
  return "low";
}

interface ConfidenceBadgeProps {
  confidence: number;
  label: string;
  size?: "sm" | "md";
}

export function ConfidenceBadge({ confidence, label, size = "md" }: ConfidenceBadgeProps) {
  const cls = LEVEL_CLASS[levelFromLabel(label)];
  const percent = `${confidence.toFixed(1)}%`;

  if (size === "sm") {
    // Baris tabel: cukup persen + warna, label penuh tetap terbaca via aria/title.
    return (
      <span
        title={`${percent} — ${label}`}
        aria-label={`Confidence ${percent} — ${label}`}
        className={`inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-semibold tabular-nums ${cls}`}
      >
        {percent}
      </span>
    );
  }

  return (
    <span
      className={`inline-flex items-center gap-2 rounded-full px-4 py-2 ${cls}`}
      role="status"
    >
      <span className="text-2xl font-bold tabular-nums">{percent}</span>
      <span className="text-sm font-medium">{label}</span>
    </span>
  );
}
