import type { Metadata } from "next";
import Link from "next/link";
import "./globals.css";
import { ThemeToggle } from "@/components/ThemeToggle";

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

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="id" suppressHydrationWarning>
      <head>
        <script dangerouslySetInnerHTML={{ __html: themeScript }} />
      </head>
      <body className="min-h-screen font-sans">
        <header className="border-b border-border">
          <div className="mx-auto flex max-w-content items-center justify-between px-6 py-4">
            <div className="flex items-baseline gap-3">
              <span className="text-xl font-bold text-primary">SawtQari</span>
              <span className="font-arabic text-lg text-text-secondary" dir="rtl" lang="ar">
                صوت القارئ
              </span>
            </div>
            <div className="flex items-center gap-6">
              <nav className="flex items-center gap-4 text-sm">
                <Link href="/" className="text-text-secondary transition-colors hover:text-primary">
                  Beranda
                </Link>
                <Link href="/qari" className="text-text-secondary transition-colors hover:text-primary">
                  Qari
                </Link>
              </nav>
              <ThemeToggle />
            </div>
          </div>
        </header>
        <main className="mx-auto max-w-content px-6 py-8">{children}</main>
      </body>
    </html>
  );
}
