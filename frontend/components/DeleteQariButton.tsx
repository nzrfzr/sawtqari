"use client";

import { deleteQari } from "@/lib/api";
import { useI18n } from "@/lib/i18n";
import { DeleteButton } from "@/components/DeleteButton";

/**
 * Wrapper client-component untuk hapus qari dari halaman server.
 * Fungsi tidak boleh dikirim dari Server Component ke Client Component,
 * jadi pemanggilan deleteQari harus hidup di sisi client.
 */
export function DeleteQariButton({ qariId, qariName }: { qariId: string; qariName: string }) {
  const { t } = useI18n();
  return (
    <DeleteButton
      label={t("qariDetail.deleteBtn")}
      confirmMessage={t("qariDetail.deleteConfirm", { name: qariName })}
      redirectTo="/qari"
      onConfirm={() => deleteQari(qariId)}
    />
  );
}
