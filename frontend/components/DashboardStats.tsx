"use client";

import Link from "next/link";
import { useEffect, useState } from "react";

import { getAuthStatus, getDashboardSummary } from "@/lib/api";
import type { DashboardSummary } from "@/types";
import { useI18n } from "@/lib/i18n";
import { SkeletonBlock } from "@/components/ui/Spinner";

/**
 * Statistik dashboard — diambil client-side karena /dashboard/summary butuh
 * cookie sesi admin (O2/D32) yang hanya ada di browser. Belum login: tampilkan
 * ajakan masuk, bukan angka. Dipakai di halaman /dashboard (khusus admin).
 */
export function DashboardStats() {
  const { t } = useI18n();
  const [summary, setSummary] = useState<DashboardSummary | null>(null);
  const [state, setState] = useState<"loading" | "ok" | "login" | "error">("loading");

  useEffect(() => {
    let aktif = true;
    (async () => {
      try {
        const me = await getAuthStatus();
        if (!aktif) return;
        if (!me.authenticated) {
          setState("login");
          return;
        }
        const data = await getDashboardSummary();
        if (!aktif) return;
        setSummary(data);
        setState("ok");
      } catch {
        if (aktif) setState("error");
      }
    })();
    return () => {
      aktif = false;
    };
  }, []);

  if (state === "loading") {
    return <SkeletonBlock className="h-24" />;
  }

  if (state === "login") {
    return (
      <p className="rounded-xl bg-muted px-4 py-3 text-sm text-text-secondary">
        {t("dashboard.statsLogin")}{" "}
        <Link href="/login?next=/dashboard" className="font-medium text-primary hover:underline">
          {t("dashboard.statsLoginLink")}
        </Link>
        . {t("dashboard.statsLoginNote")}
      </p>
    );
  }

  if (state === "error" || !summary) {
    return (
      <p className="rounded-xl bg-danger-soft px-4 py-3 text-sm text-danger">
        {t("dashboard.statsUnavailable")}
      </p>
    );
  }

  return (
    <>
      <div className="grid grid-cols-2 gap-4 sm:grid-cols-3 lg:grid-cols-5">
        <Stat label={t("dashboard.statTotalQari")} value={summary.total_qari} href="/qari" />
        <Stat label={t("dashboard.statTotalDataset")} value={summary.total_dataset} href="/logs" />
        <Stat label={t("dashboard.statTotalEmbedding")} value={summary.total_embedding} href="/qari" />
        <Stat
          label={t("dashboard.statTotalRecognition")}
          value={summary.total_recognition}
          href="/history"
        />
        <Stat
          label={t("dashboard.statProcessing")}
          value={summary.datasets_processing}
          href="/logs"
          highlight={summary.datasets_processing > 0}
        />
      </div>

      {summary.datasets_processing > 0 && (
        <p className="mt-4 rounded-xl bg-primary-soft px-4 py-3 text-sm text-primary">
          {t("dashboard.processingNote", { count: summary.datasets_processing })}{" "}
          <Link href="/logs" className="font-medium underline-offset-2 hover:underline">
            {t("dashboard.viewLogs")}
          </Link>
          .
        </p>
      )}
    </>
  );
}

function Stat({
  label,
  value,
  href,
  highlight = false,
}: {
  label: string;
  value: number;
  href: string;
  highlight?: boolean;
}) {
  return (
    <Link
      href={href}
      className={`rounded-xl px-4 py-3 transition-colors ${
        highlight ? "bg-primary-soft text-primary" : "bg-muted hover:bg-primary-soft"
      }`}
    >
      <p className={`text-xs ${highlight ? "text-primary" : "text-text-secondary"}`}>{label}</p>
      <p className="mt-1 text-2xl font-semibold tabular-nums">{value}</p>
    </Link>
  );
}
