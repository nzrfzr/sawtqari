import { IconAlert } from "@/components/ui/Icons";

/** Pesan error teknis inline — merah tanah terbatas untuk error sungguhan (design.md §2). */
export function ErrorText({ children }: { children: React.ReactNode }) {
  return (
    <p role="alert" className="flex items-start gap-2 text-sm text-danger">
      <IconAlert size={16} className="mt-0.5 shrink-0" />
      <span>{children}</span>
    </p>
  );
}

/** Banner error untuk kegagalan memuat data satu halaman/block. */
export function ErrorBanner({ children }: { children: React.ReactNode }) {
  return (
    <div
      role="alert"
      className="flex items-start gap-3 rounded-xl border border-danger/30 bg-danger-soft px-4 py-3 text-sm text-danger"
    >
      <IconAlert size={18} className="mt-0.5 shrink-0" />
      <div>{children}</div>
    </div>
  );
}
