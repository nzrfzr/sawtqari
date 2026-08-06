"use client";

import { useEffect, useState } from "react";
import { usePathname, useRouter } from "next/navigation";

import { getAuthStatus } from "@/lib/api";
import { useI18n } from "@/lib/i18n";
import { Spinner } from "@/components/ui/Spinner";

/**
 * Gerbang halaman admin (keputusan O2/D32): cek sesi via GET /auth/me.
 * Belum login -> alihkan ke /login (dengan tujuan balik via query `next`).
 * Isi halaman baru dirender setelah sesi terkonfirmasi, jadi konten admin
 * tidak pernah bocor ke pengunjung tanpa login.
 */
export function AdminGate({ children }: { children: React.ReactNode }) {
  const router = useRouter();
  const pathname = usePathname();
  const { t } = useI18n();
  const [status, setStatus] = useState<"checking" | "ok" | "denied">("checking");

  useEffect(() => {
    let aktif = true;
    getAuthStatus()
      .then((me) => {
        if (!aktif) return;
        if (me.authenticated) {
          setStatus("ok");
        } else {
          setStatus("denied");
          router.replace(`/login?next=${encodeURIComponent(pathname)}`);
        }
      })
      .catch(() => {
        // Backend tak terjangkau — tetap paksa login; halaman login menampilkan error.
        if (!aktif) return;
        setStatus("denied");
        router.replace(`/login?next=${encodeURIComponent(pathname)}`);
      });
    return () => {
      aktif = false;
    };
  }, [router, pathname]);

  if (status !== "ok") {
    return (
      <div className="flex justify-center py-16">
        <Spinner label={t("gate.checking")} />
      </div>
    );
  }
  return <>{children}</>;
}
