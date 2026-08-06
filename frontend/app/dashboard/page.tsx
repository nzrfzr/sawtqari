"use client";

import { AdminGate } from "@/components/AdminGate";
import { AppearanceSettings } from "@/components/AppearanceSettings";
import { DashboardStats } from "@/components/DashboardStats";
import { HealthStatus } from "@/components/HealthStatus";
import { PageHeader } from "@/components/ui/PageHeader";
import { useI18n } from "@/lib/i18n";

/** Dashboard statistik sistem — dipindah dari beranda menjadi halaman khusus
 * admin (permintaan user: beranda = recognition; menu manajemen tersembunyi
 * dari pengunjung biasa). */
export default function DashboardPage() {
  const { t } = useI18n();
  return (
    <AdminGate>
      <div className="space-y-8">
        <PageHeader title={t("dashboard.title")}>
          <DashboardStats />
        </PageHeader>
        <AppearanceSettings />
        <HealthStatus />
      </div>
    </AdminGate>
  );
}
