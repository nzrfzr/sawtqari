import type { QariCategory } from "@/types";

/** Label tampil untuk 4 kategori qari (PRD §3.2). */
export const CATEGORY_LABELS: Record<QariCategory, string> = {
  rawafed: "Rawafed",
  injaz: "Injaz",
  hub_media: "Hub Media",
  fit: "Fit",
};

/** Contoh qari per kategori — dipakai sebagai petunjuk di form. */
export const CATEGORY_EXAMPLES: Record<QariCategory, string> = {
  rawafed: "cth. Alaa Aqel, Ayoub Musab",
  injaz: "cth. Abdul Basit, Abdurrahman Sudais",
  hub_media: "cth. Muhammad Al Faqih",
  fit: "cth. Abdul Aziz Shuraim",
};
