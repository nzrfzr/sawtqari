import { Suspense } from "react";

import { QariManager } from "@/components/QariManager";

/** Halaman daftar qari + form tambah (planning.md Fase 1) — khusus admin.
 * Konten sepenuhnya client-side (filter via query params + teks terjemahan);
 * Suspense dibutuhkan karena QariManager membaca useSearchParams. */
export default function QariPage() {
  return (
    <Suspense>
      <QariManager />
    </Suspense>
  );
}
