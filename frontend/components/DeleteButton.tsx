"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";

import { useI18n } from "@/lib/i18n";

interface DeleteButtonProps {
  onConfirm: () => Promise<void>;
  label: string;
  confirmMessage: string;
  redirectTo?: string;
  small?: boolean;
}

/** Tombol hapus dengan konfirmasi — aksi destruktif wajib konfirmasi (api.md §2). */
export function DeleteButton({
  onConfirm,
  label,
  confirmMessage,
  redirectTo,
  small = false,
}: DeleteButtonProps) {
  const router = useRouter();
  const { t } = useI18n();
  const [busy, setBusy] = useState(false);

  async function handleClick() {
    if (!window.confirm(confirmMessage)) return;
    setBusy(true);
    try {
      await onConfirm();
      if (redirectTo) {
        router.push(redirectTo);
      }
      router.refresh();
    } finally {
      setBusy(false);
    }
  }

  return (
    <button
      type="button"
      onClick={handleClick}
      disabled={busy}
      className={
        small
          ? "text-xs text-text-secondary underline-offset-2 hover:text-primary hover:underline disabled:opacity-60"
          : "rounded-[10px] border border-border px-4 py-2 text-sm text-text-secondary transition-colors hover:border-primary hover:text-primary disabled:opacity-60"
      }
    >
      {busy ? t("common.deleting") : label}
    </button>
  );
}
