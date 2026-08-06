"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";

import { getAuthStatus, logoutAdmin } from "@/lib/api";
import { useI18n } from "@/lib/i18n";
import type { TranslationKey } from "@/lib/i18n-strings";
import {
  IconClose,
  IconDashboard,
  IconHistory,
  IconLogs,
  IconMenu,
  IconUser,
  IconWaveform,
} from "@/components/ui/Icons";

type NavIcon = (props: { size?: number; className?: string }) => React.ReactNode;

interface NavItem {
  href: string;
  labelKey: TranslationKey;
  icon: NavIcon;
}

/** Menu publik — terlihat semua pengunjung (recognition = beranda user). */
const PUBLIC_ITEMS: NavItem[] = [
  { href: "/", labelKey: "nav.recognition", icon: IconWaveform },
  { href: "/history", labelKey: "nav.history", icon: IconHistory },
];

/** Menu admin — hanya muncul di halaman manajemen saat login (keputusan user:
 * halaman qari & log tidak tampil untuk pengunjung biasa). */
const ADMIN_ITEMS: NavItem[] = [
  { href: "/dashboard", labelKey: "nav.dashboard", icon: IconDashboard },
  { href: "/qari", labelKey: "nav.qari", icon: IconUser },
  { href: "/logs", labelKey: "nav.logs", icon: IconLogs },
];

const ADMIN_PATH_PREFIXES = ["/dashboard", "/qari", "/logs"];

/** Halaman manajemen? Menu user & admin dipisah per konteks halaman —
 * halaman admin menampilkan menu admin saja, begitu pula sebaliknya. */
function isAdminPage(pathname: string): boolean {
  return ADMIN_PATH_PREFIXES.some(
    (prefix) => pathname === prefix || pathname.startsWith(`${prefix}/`)
  );
}

function isActive(pathname: string, href: string): boolean {
  if (href === "/") return pathname === "/";
  return pathname === href || pathname.startsWith(`${href}/`);
}

/**
 * Navigasi header — highlight halaman aktif, responsif: menu hamburger di
 * layar kecil (planning.md Fase 5: responsive tablet & desktop).
 * Item manajemen (dashboard/qari/log) disembunyikan untuk non-admin.
 */
export function HeaderNav() {
  const pathname = usePathname();
  const router = useRouter();
  const { t } = useI18n();
  const [open, setOpen] = useState(false);
  const [adminUser, setAdminUser] = useState<string | null>(null);

  // Status sesi admin (O2/D32) — menentukan menu admin & tombol Masuk/Keluar.
  useEffect(() => {
    let aktif = true;
    getAuthStatus()
      .then((me) => {
        if (aktif) setAdminUser(me.authenticated ? me.username : null);
      })
      .catch(() => {
        // Backend offline — anggap belum login; halaman menampilkan error sendiri.
      });
    return () => {
      aktif = false;
    };
  }, [pathname]);

  async function handleLogout() {
    try {
      await logoutAdmin();
    } catch {
      // Sesi in-memory mungkin sudah hilang (restart backend) — lanjut saja.
    }
    setAdminUser(null);
    router.replace("/");
    router.refresh();
  }

  const items =
    adminUser && isAdminPage(pathname) ? ADMIN_ITEMS : PUBLIC_ITEMS;

  const sessionControl = adminUser ? (
    <button
      type="button"
      onClick={handleLogout}
      title={t("nav.loggedInAs", { user: adminUser })}
      className="rounded-[10px] px-3 py-2 text-sm font-medium text-text-secondary transition-colors hover:bg-muted hover:text-danger"
    >
      {t("nav.logout")} ({adminUser})
    </button>
  ) : (
    <Link
      href="/login"
      className={`rounded-[10px] px-3 py-2 text-sm font-medium transition-colors ${
        pathname.startsWith("/login")
          ? "bg-primary-soft text-primary"
          : "text-text-secondary hover:bg-muted hover:text-primary"
      }`}
    >
      {t("nav.login")}
    </Link>
  );

  const links = (vertical: boolean) =>
    items.map(({ href, labelKey, icon: Icon }) => {
      const active = isActive(pathname, href);
      return (
        <Link
          key={href}
          href={href}
          onClick={() => setOpen(false)}
          aria-current={active ? "page" : undefined}
          className={`flex items-center gap-2 rounded-[10px] text-sm font-medium transition-colors ${
            vertical ? "px-3 py-2.5" : "px-3 py-2"
          } ${
            active
              ? "bg-primary-soft text-primary"
              : "text-text-secondary hover:bg-muted hover:text-primary"
          }`}
        >
          <Icon size={17} />
          <span>{t(labelKey)}</span>
        </Link>
      );
    });

  return (
    <>
      {/* Desktop / tablet */}
      <nav className="hidden items-center gap-1 md:flex" aria-label={t("nav.mainAria")}>
        {links(false)}
        {sessionControl}
      </nav>

      {/* Mobile: tombol hamburger */}
      <button
        type="button"
        onClick={() => setOpen((v) => !v)}
        aria-expanded={open}
        aria-label={open ? t("nav.closeMenu") : t("nav.openMenu")}
        className="flex h-9 w-9 items-center justify-center rounded-[10px] text-text-secondary transition-colors hover:bg-muted hover:text-primary md:hidden"
      >
        {open ? <IconClose /> : <IconMenu />}
      </button>

      {/* Panel menu mobile — muncul di bawah header */}
      {open && (
        <nav
          className="absolute inset-x-0 top-full border-b border-border bg-surface px-4 py-3 shadow-card md:hidden"
          aria-label={t("nav.mobileAria")}
        >
          <div className="flex flex-col gap-1">
            {links(true)}
            {sessionControl}
          </div>
        </nav>
      )}
    </>
  );
}
