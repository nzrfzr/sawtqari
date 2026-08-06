"use client";

import { useState } from "react";
import { useRouter, useSearchParams } from "next/navigation";

import { loginAdmin } from "@/lib/api";
import { apiErrorMessage, useI18n } from "@/lib/i18n";
import { IconUser } from "@/components/ui/Icons";

/**
 * Form login admin (keputusan O2/D32). Setelah sukses, kembali ke halaman
 * asal via query param `next` (default: dashboard).
 */
export function LoginForm() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const { t } = useI18n();
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const target = searchParams.get("next") ?? "/";

  async function handleSubmit(event: React.FormEvent) {
    event.preventDefault();
    setError(null);
    setLoading(true);
    try {
      await loginAdmin(username, password);
      // Tujuan hanya boleh path internal — hindari open redirect.
      const next = target.startsWith("/") && !target.startsWith("//") ? target : "/";
      router.replace(next);
      router.refresh(); // Data halaman admin di-SSR tanpa cookie; paksa ambil ulang.
    } catch (err) {
      setError(apiErrorMessage(t, err, "login.failed"));
      setLoading(false);
    }
  }

  const fieldClass =
    "w-full rounded-[10px] border border-border bg-surface px-3 py-2 text-sm focus:border-primary focus:outline-none";

  return (
    <section className="mx-auto max-w-md">
      <div className="rounded-2xl border border-border bg-surface p-8 shadow-card">
        <div className="mb-6 flex items-center gap-3">
          <span className="flex h-12 w-12 items-center justify-center rounded-xl bg-primary-soft text-primary">
            <IconUser size={24} />
          </span>
          <div>
            <h1 className="text-xl font-bold tracking-tight">{t("login.title")}</h1>
          </div>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label htmlFor="username" className="mb-1.5 block text-sm font-medium">
              {t("login.username")}
            </label>
            <input
              id="username"
              name="username"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              autoComplete="username"
              required
              className={fieldClass}
            />
          </div>
          <div>
            <label htmlFor="password" className="mb-1.5 block text-sm font-medium">
              {t("login.password")}
            </label>
            <input
              id="password"
              name="password"
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              autoComplete="current-password"
              required
              className={fieldClass}
            />
          </div>

          {error && (
            <p role="alert" className="rounded-xl bg-danger-soft px-4 py-3 text-sm text-danger">
              {error}
            </p>
          )}

          <button
            type="submit"
            disabled={loading}
            className="w-full rounded-[10px] bg-primary px-4 py-2.5 text-sm font-semibold text-white transition-colors hover:bg-primary-hover disabled:opacity-60"
          >
            {loading ? t("login.submitting") : t("login.submit")}
          </button>
        </form>
      </div>
    </section>
  );
}
