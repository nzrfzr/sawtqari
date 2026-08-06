"use client";

import { useEffect, useState } from "react";

import { getHealth } from "@/lib/api";
import type { HealthResponse } from "@/types";
import { useI18n } from "@/lib/i18n";
import { SkeletonBlock } from "@/components/ui/Spinner";
import { IconAlert, IconCheck } from "@/components/ui/Icons";

/** Kartu status sistem (API & database) untuk dashboard admin.
 * Endpoint /health publik, tetapi dirender client karena hidup di halaman
 * admin yang semua teksnya mengikuti bahasa aktif. */
export function HealthStatus() {
  const { t } = useI18n();
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [checked, setChecked] = useState(false);

  useEffect(() => {
    let aktif = true;
    getHealth()
      .then((data) => {
        if (aktif) setHealth(data);
      })
      .catch(() => {
        // Backend offline — status tetap null, kartu menampilkan Offline.
      })
      .finally(() => {
        if (aktif) setChecked(true);
      });
    return () => {
      aktif = false;
    };
  }, []);

  if (!checked) {
    return <SkeletonBlock className="h-24" />;
  }

  const apiOk = health !== null;
  const dbOk = health?.database === "ok";

  return (
    <section className="grid gap-4 sm:grid-cols-2">
      <StatusCard
        title={t("dashboard.healthApi")}
        ok={apiOk}
        detail={apiOk ? t("dashboard.apiOkDetail") : t("dashboard.apiDown")}
      />
      <StatusCard
        title={t("dashboard.healthDb")}
        ok={dbOk}
        detail={health ? (dbOk ? t("dashboard.dbConnected") : t("dashboard.dbFailed")) : t("dashboard.notChecked")}
      />
    </section>
  );
}

function StatusCard({ title, ok, detail }: { title: string; ok: boolean; detail: string }) {
  const { t } = useI18n();
  return (
    <div className="flex items-center justify-between rounded-xl border border-border bg-surface p-6 shadow-card">
      <div>
        <h2 className="font-semibold">{title}</h2>
        <p className="mt-1 text-sm text-text-secondary">{detail}</p>
      </div>
      {/* design.md §7: status selalu disertai teks, bukan warna saja */}
      <span
        className={`inline-flex items-center gap-1.5 rounded-full px-3 py-1 text-sm font-medium ${
          ok ? "bg-primary-soft text-primary" : "bg-danger-soft text-danger"
        }`}
      >
        {ok ? <IconCheck size={15} /> : <IconAlert size={15} />}
        {ok ? t("dashboard.statusOk") : t("dashboard.statusOffline")}
      </span>
    </div>
  );
}
