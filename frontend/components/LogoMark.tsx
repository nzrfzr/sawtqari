/**
 * Logo mark SawtQari — SVG inline buatan sendiri (pola D28, tanpa library).
 * Siluet lengkung mihrab + bar gelombang suara (design.md §4), warna mengikuti
 * `currentColor` sehingga otomatis ikut token tema (light/dark + RTL aman).
 */
export function LogoMark({ size = 34, className = "" }: { size?: number; className?: string }) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 48 48"
      fill="none"
      aria-hidden
      className={className}
    >
      {/* Lengkung mihrab */}
      <path
        d="M24 4C15.2 4 8 11.2 8 20v20a4 4 0 0 0 4 4h24a4 4 0 0 0 4-4V20c0-8.8-7.2-16-16-16Z"
        stroke="currentColor"
        strokeWidth="2.5"
        strokeLinejoin="round"
      />
      {/* Gelombang suara — simetris di tengah lengkungan */}
      <path d="M14 25v6" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" />
      <path d="M19 22v12" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" />
      <path d="M24 19v18" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" />
      <path d="M29 22v12" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" />
      <path d="M34 25v6" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" />
    </svg>
  );
}
