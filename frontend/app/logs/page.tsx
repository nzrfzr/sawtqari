"use client";

import { PreprocessingLogs } from "@/components/PreprocessingLogs";
import { AdminGate } from "@/components/AdminGate";
import { PageHeader } from "@/components/ui/PageHeader";
import { useI18n } from "@/lib/i18n";

/** Halaman log preprocessing dataset (planning.md Fase 4) — khusus admin (O2/D32). */
export default function LogsPage() {
  const { t } = useI18n();
  return (
    <AdminGate>
      <div className="space-y-6">
        <PageHeader title={t("logs.title")} />
        <PreprocessingLogs />
      </div>
    </AdminGate>
  );
}
