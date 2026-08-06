"use client";

import { RecognitionStudio } from "@/components/RecognitionStudio";
import { PageHeader } from "@/components/ui/PageHeader";
import { useI18n } from "@/lib/i18n";

/** Beranda = recognition, dashboard untuk pengguna umum (permintaan user).
 * Halaman statistik sistem pindah ke /dashboard khusus admin. */
export default function Home() {
  const { t } = useI18n();
  return (
    <div className="space-y-8">
      <PageHeader title={t("home.title")} />
      <RecognitionStudio />
    </div>
  );
}
