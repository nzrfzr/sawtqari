import { QariDetailManager } from "@/components/QariDetailManager";

/** Halaman detail qari: profil + manajemen dataset (planning.md Fase 1) —
 * khusus admin. Konten client-side agar teks mengikuti bahasa aktif. */
export default function QariDetailPage({ params }: { params: { id: string } }) {
  return <QariDetailManager qariId={params.id} />;
}
