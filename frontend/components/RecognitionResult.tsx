"use client";

import type { RecognitionResponse } from "@/types";
import { confidenceLabel, useI18n } from "@/lib/i18n";
import type { TranslationKey } from "@/lib/i18n-strings";
import { ConfidenceBadge } from "@/components/ui/ConfidenceBadge";
import { IconWaveform } from "@/components/ui/Icons";

/** Tampilan hasil recognition: identitas qari + tabel Top-5 (PRD §7). */
export function RecognitionResult({ recognition }: { recognition: RecognitionResponse }) {
  const { t } = useI18n();
  const { result, top5, model_version } = recognition;
  const found = result.qari_id !== null;

  return (
    <div className="space-y-6">
      {found ? (
        <section className="relative overflow-hidden rounded-t-[3rem] rounded-b-2xl border border-border bg-surface p-8 text-center shadow-card">
          <div
            className="pattern-geo pointer-events-none absolute -right-8 -top-8 h-40 w-40 opacity-[0.06]"
            aria-hidden
          />
          <p className="relative text-sm text-text-secondary">{t("result.identified")}</p>
          <h2 className="relative mt-2 text-3xl font-bold tracking-tight">{result.name}</h2>
          <p className="relative mt-1.5 inline-flex items-center gap-2 text-sm text-text-secondary">
            <span className="rounded-full bg-primary-soft px-3 py-1 text-xs font-medium text-primary">
              {result.category ? t(`category.label.${result.category}` as TranslationKey) : "-"}
            </span>
          </p>
          <div className="relative mt-5 flex justify-center">
            <ConfidenceBadge
              confidence={result.confidence}
              label={confidenceLabel(t, result.confidence_label)}
            />
          </div>
        </section>
      ) : (
        <section className="rounded-t-[3rem] rounded-b-2xl border border-border bg-surface p-8 text-center shadow-card">
          <div className="mx-auto mb-4 flex h-14 w-14 items-center justify-center rounded-full bg-muted text-text-secondary">
            <IconWaveform size={26} />
          </div>
          {/* PRD §16: pesan baku saat tidak ada kecocokan */}
          <h2 className="text-2xl font-bold">{t("result.notFoundTitle")}</h2>
          <p className="mx-auto mt-2 max-w-prose text-text-secondary">
            {t("result.notFoundDesc", {
              confidence: result.confidence.toFixed(1),
              label: confidenceLabel(t, result.confidence_label),
            })}
          </p>
        </section>
      )}

      {top5.length > 0 && (
        <section className="rounded-2xl border border-border bg-surface p-6 shadow-card">
          <h3 className="font-semibold">{t("result.top5")}</h3>
          <div className="mt-4 overflow-x-auto">
            <table className="w-full min-w-[520px] text-sm">
              <thead>
                <tr className="border-b border-border text-start text-text-secondary">
                  <th className="py-2 pe-4 text-start font-medium">{t("result.rank")}</th>
                  <th className="py-2 pe-4 text-start font-medium">{t("result.qariName")}</th>
                  <th className="py-2 pe-4 text-start font-medium">{t("result.category")}</th>
                  <th className="py-2 pe-4 text-start font-medium">{t("result.finalScore")}</th>
                  <th className="py-2 text-start font-medium">{t("result.matchedSegments")}</th>
                </tr>
              </thead>
              <tbody>
                {top5.map((candidate) => {
                  const isWinner = candidate.rank === 1 && found;
                  return (
                    <tr
                      key={candidate.rank}
                      className={`border-b border-border last:border-b-0 ${
                        isWinner ? "bg-primary-soft/60" : ""
                      }`}
                    >
                      <td className={`py-2.5 pe-4 tabular-nums ${isWinner ? "font-bold text-primary" : ""}`}>
                        #{candidate.rank}
                      </td>
                      <td className={`py-2.5 pe-4 font-medium ${isWinner ? "text-primary" : ""}`}>
                        {candidate.name}
                      </td>
                      <td className="py-2.5 pe-4 text-text-secondary">
                        {t(`category.label.${candidate.category}` as TranslationKey)}
                      </td>
                      <td className="py-2.5 pe-4 tabular-nums">{candidate.score.toFixed(1)}%</td>
                      <td className="py-2.5 tabular-nums text-text-secondary">
                        {candidate.matched_segments}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
          <p className="mt-3 text-xs text-text-secondary">
            {t("result.model")}: {model_version}
          </p>
        </section>
      )}
    </div>
  );
}
