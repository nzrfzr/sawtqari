import type { Metadata } from "next";
import "./globals.css";
import { BrandMark } from "@/components/BrandMark";
import { HeaderNav } from "@/components/HeaderNav";
import { ThemeToggle } from "@/components/ThemeToggle";
import { LanguageSwitcher } from "@/components/LanguageSwitcher";
import { FooterNote } from "@/components/FooterNote";
import { LanguageProvider } from "@/lib/i18n";

export const metadata: Metadata = {
  title: "SawtQari",
  description: "Pengenalan identitas qari berdasarkan suara (speaker recognition).",
};

// Set tema sebelum hydrate agar tidak ada flash warna yang salah (design.md §5).
const themeScript = `(function () {
  try {
    var stored = localStorage.getItem("theme");
    var prefersDark = window.matchMedia("(prefers-color-scheme: dark)").matches;
    if (stored === "dark" || (!stored && prefersDark)) {
      document.documentElement.classList.add("dark");
    }
  } catch (e) {}
})();`;

// Terapkan bahasa + arah teks sebelum hydrate agar tidak ada flash LTR/RTL.
const langScript = `(function () {
  try {
    var lang = localStorage.getItem("lang");
    if (lang === "ar") {
      document.documentElement.lang = "ar";
      document.documentElement.dir = "rtl";
    } else if (lang === "en") {
      document.documentElement.lang = "en";
    }
  } catch (e) {}
})();`;

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="id" suppressHydrationWarning>
      <head>
        <script dangerouslySetInnerHTML={{ __html: themeScript }} />
        <script dangerouslySetInnerHTML={{ __html: langScript }} />
        {/* Font design.md §3 — dimuat runtime agar build Docker tidak bergantung
            pada jaringan; fallback sans-serif/serif tetap rapi jika offline. */}
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link rel="preconnect" href="https://fonts.gstatic.com" crossOrigin="anonymous" />
        {/* Font dimuat di root layout sehingga berlaku untuk semua halaman. */}
        {/* eslint-disable-next-line @next/next/no-page-custom-font */}
        <link
          href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Noto+Naskh+Arabic:wght@400;500;600;700&display=swap"
          rel="stylesheet"
        />
      </head>
      <body className="min-h-screen font-sans">
        <LanguageProvider>
        {/* relative: anchor panel menu mobile (HeaderNav) */}
        <header className="relative border-b border-border">
          <div className="mx-auto flex max-w-content items-center justify-between gap-4 px-6 py-4">
            {/* Brand header — mode teks/logo configurable admin via app_config (D37) */}
            <BrandMark />
            <div className="flex items-center gap-2 md:gap-4">
              <HeaderNav />
              <LanguageSwitcher />
              <ThemeToggle />
            </div>
          </div>
        </header>
        <main className="mx-auto max-w-content px-6 py-8">{children}</main>
        <footer className="mx-auto max-w-content px-6 pb-8">
          <FooterNote />
        </footer>
        </LanguageProvider>
      </body>
    </html>
  );
}
