import Link from "next/link";
import { notFound } from "next/navigation";

import { getQari } from "@/lib/api";
import { CATEGORY_LABELS } from "@/lib/categories";
import { DatasetManager } from "@/components/DatasetManager";
import { DeleteButton } from "@/components/DeleteButton";
import { deleteQari } from "@/lib/api";

interface QariDetailPageProps {
  params: { id: string };
}

/** Halaman detail qari: profil + manajemen dataset (planning.md Fase 1). */
export default async function QariDetailPage({ params }: QariDetailPageProps) {
  let qari;
  try {
    qari = await getQari(params.id);
  } catch {
    notFound();
  }

  return (
    <div className="space-y-6">
      <Link href="/qari" className="text-sm text-text-secondary hover:text-primary">
        ← Kembali ke daftar qari
      </Link>

      {/* Card profil — border-radius atas besar ala lengkung mihrab (design.md §4) */}
      <section className="rounded-t-[3rem] rounded-b-2xl border border-border bg-surface p-8 shadow-card">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div>
            <h1 className="text-3xl font-bold">{qari.name}</h1>
            {qari.name_arabic && (
              <p className="mt-1 font-arabic text-2xl text-text-secondary" dir="rtl" lang="ar">
                {qari.name_arabic}
              </p>
            )}
            <div className="mt-3 flex flex-wrap items-center gap-3 text-sm text-text-secondary">
              <span className="rounded-full bg-primary-soft px-3 py-1 text-xs font-medium text-primary">
                {CATEGORY_LABELS[qari.category]}
              </span>
              {qari.country && <span>{qari.country}</span>}
            </div>
          </div>
          <DeleteButton
            label="Hapus Qari"
            confirmMessage={`Hapus qari "${qari.name}" beserta SEMUA dataset & datanya? Aksi ini tidak bisa dibatalkan.`}
            redirectTo="/qari"
            onConfirm={() => deleteQari(qari.id)}
          />
        </div>

        <div className="mt-6 grid grid-cols-2 gap-4 sm:grid-cols-3">
          <Stat label="Dataset" value={qari.dataset_count} />
          <Stat label="Embedding" value={qari.embedding_count} />
          <Stat
            label="Terdaftar"
            value={new Date(qari.created_at).toLocaleDateString("id-ID")}
          />
        </div>
      </section>

      <DatasetManager qariId={qari.id} />
    </div>
  );
}

function Stat({ label, value }: { label: string; value: number | string }) {
  return (
    <div className="rounded-xl bg-muted px-4 py-3">
      <p className="text-xs text-text-secondary">{label}</p>
      <p className="mt-1 text-lg font-semibold">{value}</p>
    </div>
  );
}
