import { getHealth } from "@/lib/api";

// Halaman placeholder Fase 0: belum ada konten nyata (planning.md),
// cukup membuktikan FE ↔ BE ↔ DB tersambung lewat health check.
export default async function Home() {
  let health: { status: string; database: string } | null = null;
  let errorMessage: string | null = null;

  try {
    health = await getHealth();
  } catch {
    errorMessage = "Backend tidak dapat dihubungi.";
  }

  const apiOk = health !== null;
  const dbOk = health?.database === "ok";

  return (
    <div className="space-y-8">
      <section className="rounded-t-[3rem] rounded-b-2xl border border-border bg-surface p-8 shadow-card">
        <h1 className="text-3xl font-bold">Selamat datang di SawtQari</h1>
        <p className="mt-2 max-w-prose text-text-secondary">
          Aplikasi personal untuk mengenali identitas qari dari suara menggunakan speaker
          recognition. Proyek sedang dalam <strong>Fase 0 — Setup &amp; Fondasi</strong>; fitur
          CRUD qari, dataset, dan recognition menyusul di fase berikutnya.
        </p>
      </section>

      <section className="grid gap-4 sm:grid-cols-2">
        <StatusCard
          title="API Backend"
          ok={apiOk}
          detail={apiOk ? "Terhubung — /health OK" : (errorMessage ?? "Tidak tersedia")}
        />
        <StatusCard
          title="Database (PostgreSQL)"
          ok={dbOk}
          detail={health ? (dbOk ? "Terhubung" : "Gagal koneksi") : "Belum dicek"}
        />
      </section>
    </div>
  );
}

function StatusCard({ title, ok, detail }: { title: string; ok: boolean; detail: string }) {
  return (
    <div className="flex items-center justify-between rounded-xl border border-border bg-surface p-6 shadow-card">
      <div>
        <h2 className="font-semibold">{title}</h2>
        <p className="mt-1 text-sm text-text-secondary">{detail}</p>
      </div>
      {/* design.md §7: status selalu disertai teks, bukan warna saja */}
      <span
        className={`rounded-full px-3 py-1 text-sm font-medium ${
          ok ? "bg-primary-soft text-primary" : "bg-muted text-text-secondary"
        }`}
      >
        {ok ? "OK" : "Offline"}
      </span>
    </div>
  );
}
