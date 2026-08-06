"use client";

import { useEffect, useRef, useState } from "react";
import type { FormEvent } from "react";

import type { RecognitionResponse, YouTubeJob } from "@/types";
import {
  getYoutubeJob,
  recognizeMicrophone,
  startYoutubeRecognition,
} from "@/lib/api";
import { apiErrorMessage, useI18n, type Translate } from "@/lib/i18n";
import { RecognitionResult } from "@/components/RecognitionResult";
import { ErrorText } from "@/components/ui/ErrorFeedback";
import { ProgressBar } from "@/components/ui/ProgressBar";
import { Spinner } from "@/components/ui/Spinner";
import { IconLink, IconMic, IconSquare } from "@/components/ui/Icons";

// PRD §6: rekaman mikrofon 15–20 detik; backend menolak di bawah 5 detik.
const MAX_RECORD_SECONDS = 20;
const POLL_INTERVAL_MS = 2000;

type Tab = "microphone" | "youtube";

/** Pesan progres terpisah download vs analisis (PRD §6.2). */
function stageLabel(t: Translate, job: YouTubeJob): string {
  if (job.status === "downloading") return t("studio.stageDownload");
  return t("studio.stageAnalyze");
}

/** Waveform sederhana saat merekam — batang bergoyang (design.md §5). */
function Waveform() {
  const heights = [12, 22, 30, 18, 34, 24, 14, 26, 16];
  return (
    <div className="flex h-10 items-center gap-1" aria-hidden>
      {heights.map((h, i) => (
        <span
          key={i}
          className="wave-bar w-1.5 rounded-full bg-primary"
          style={{ height: `${h}px`, animationDelay: `${i * 0.1}s` }}
        />
      ))}
    </div>
  );
}

export function RecognitionStudio() {
  const { t } = useI18n();
  const [tab, setTab] = useState<Tab>("microphone");
  const [recognition, setRecognition] = useState<RecognitionResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  // --- Mode Mikrofon ---
  const [recording, setRecording] = useState(false);
  const [elapsed, setElapsed] = useState(0);
  const [analyzing, setAnalyzing] = useState(false);
  const recorderRef = useRef<MediaRecorder | null>(null);
  const streamRef = useRef<MediaStream | null>(null);
  const chunksRef = useRef<Blob[]>([]);
  const startedAtRef = useRef<number>(0);
  const timerRef = useRef<number | null>(null);

  // --- Mode YouTube ---
  const [url, setUrl] = useState("");
  const [job, setJob] = useState<YouTubeJob | null>(null);
  const [submitting, setSubmitting] = useState(false);

  function resetResult() {
    setRecognition(null);
    setError(null);
  }

  function stopTimer() {
    if (timerRef.current !== null) {
      clearInterval(timerRef.current);
      timerRef.current = null;
    }
  }

  function releaseMicrophone() {
    streamRef.current?.getTracks().forEach((track) => track.stop());
    streamRef.current = null;
  }

  async function sendRecording(durationSeconds: number) {
    const recorder = recorderRef.current;
    const mimeType = recorder?.mimeType ?? "audio/webm";
    const blob = new Blob(chunksRef.current, { type: mimeType });
    chunksRef.current = [];
    if (blob.size === 0 || durationSeconds < 5) {
      setError(t("studio.tooShort"));
      return;
    }
    const extension = mimeType.includes("ogg") ? "ogg" : "webm";
    setAnalyzing(true);
    try {
      const result = await recognizeMicrophone(blob, `rekaman.${extension}`);
      setRecognition(result);
    } catch (err) {
      setError(apiErrorMessage(t, err, "studio.recognitionFailed"));
    } finally {
      setAnalyzing(false);
    }
  }

  async function startRecording() {
    resetResult();
    setJob(null);
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      streamRef.current = stream;
      const mimeType = ["audio/webm", "audio/ogg"].find((t) =>
        typeof MediaRecorder !== "undefined" ? MediaRecorder.isTypeSupported(t) : false,
      );
      const recorder = new MediaRecorder(stream, mimeType ? { mimeType } : undefined);
      recorderRef.current = recorder;
      chunksRef.current = [];
      recorder.ondataavailable = (event) => {
        if (event.data.size > 0) chunksRef.current.push(event.data);
      };
      recorder.onstop = () => {
        const duration = (Date.now() - startedAtRef.current) / 1000;
        releaseMicrophone();
        void sendRecording(duration);
      };
      recorder.start(250);
      startedAtRef.current = Date.now();
      setRecording(true);
      setElapsed(0);
      timerRef.current = window.setInterval(() => {
        const seconds = (Date.now() - startedAtRef.current) / 1000;
        setElapsed(seconds);
        if (seconds >= MAX_RECORD_SECONDS) stopRecording();
      }, 200);
    } catch {
      setError(t("studio.micDenied"));
    }
  }

  function stopRecording() {
    stopTimer();
    if (recorderRef.current && recorderRef.current.state !== "inactive") {
      recorderRef.current.stop();
    }
    setRecording(false);
  }

  async function handleYoutubeSubmit(event: FormEvent) {
    event.preventDefault();
    const trimmed = url.trim();
    if (!trimmed) return;
    resetResult();
    setJob(null);
    setSubmitting(true);
    try {
      const { job_id } = await startYoutubeRecognition(trimmed);
      setJob({
        job_id,
        status: "downloading",
        progress_stage: "download",
        error: null,
        result: null,
      });
    } catch (err) {
      setError(apiErrorMessage(t, err, "studio.startFailed"));
    } finally {
      setSubmitting(false);
    }
  }

  // Polling selama job YouTube aktif; berhenti saat done/failed.
  const jobActive = job !== null && (job.status === "downloading" || job.status === "analyzing");
  useEffect(() => {
    if (!jobActive || job === null) return;
    const jobId = job.job_id;
    const timer = setInterval(async () => {
      try {
        const updated = await getYoutubeJob(jobId);
        setJob(updated);
        if (updated.status === "done") {
          if (updated.result) setRecognition(updated.result);
        } else if (updated.status === "failed") {
          setError(updated.error ?? t("studio.jobFailed"));
        }
      } catch (err) {
        setError(apiErrorMessage(t, err, "studio.jobStatusFailed"));
      }
    }, POLL_INTERVAL_MS);
    return () => clearInterval(timer);
    // Hanya job_id yang relevan — hindari restart polling tiap update status.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [jobActive, job?.job_id]);

  const tabButton = (value: Tab, label: string, icon: React.ReactNode) => (
    <button
      type="button"
      onClick={() => {
        setTab(value);
        resetResult();
      }}
      aria-pressed={tab === value}
      className={`flex items-center gap-2 rounded-full px-5 py-2 text-sm font-medium transition-colors ${
        tab === value
          ? "bg-primary text-white shadow-card"
          : "bg-muted text-text-secondary hover:text-primary"
      }`}
    >
      {icon}
      {label}
    </button>
  );

  const remaining = Math.max(0, MAX_RECORD_SECONDS - Math.floor(elapsed));

  return (
    <div className="space-y-6">
      <div className="flex gap-2">
        {tabButton("microphone", t("studio.tabMicrophone"), <IconMic size={16} />)}
        {tabButton("youtube", t("studio.tabYouTube"), <IconLink size={16} />)}
      </div>

      {tab === "microphone" && (
        <section className="rounded-2xl border border-border bg-surface p-6 shadow-card sm:p-8">
          <h2 className="font-semibold">{t("studio.micTitle")}</h2>
          <p className="mt-1 text-sm text-text-secondary">
            {t("studio.micDesc")}
          </p>

          <div className="mt-6 flex flex-col items-center gap-4">
            {recording ? (
              <>
                <Waveform />
                {/* Timer countdown terlihat jelas (design.md §5) */}
                <p className="text-4xl font-bold tabular-nums text-primary">
                  {remaining}
                  <span className="ms-1 text-base font-medium text-text-secondary">
                    {t("studio.secondsShort")}
                  </span>
                </p>
                <p className="text-sm text-text-secondary">
                  {t("studio.recordingNote", { seconds: MAX_RECORD_SECONDS })}
                </p>
                <button
                  type="button"
                  onClick={stopRecording}
                  className="flex items-center gap-2 rounded-full bg-primary px-6 py-3 text-sm font-semibold text-white transition-colors hover:bg-primary-hover"
                >
                  <IconSquare size={15} />
                  {t("studio.stopAnalyze")}
                </button>
              </>
            ) : analyzing ? (
              <div className="py-6">
                <Spinner label={t("studio.analyzing")} />
              </div>
            ) : (
              <>
                {/* Tombol rekam besar berbentuk lingkaran (design.md §5) */}
                <button
                  type="button"
                  onClick={() => void startRecording()}
                  aria-label={t("studio.startRecordAria")}
                  className="flex h-20 w-20 items-center justify-center rounded-full bg-primary text-white shadow-card transition-transform hover:scale-105 hover:bg-primary-hover"
                >
                  <IconMic size={32} />
                </button>
                <p className="text-sm text-text-secondary">{t("studio.clickToRecord")}</p>
              </>
            )}
          </div>
        </section>
      )}

      {tab === "youtube" && (
        <section className="rounded-2xl border border-border bg-surface p-6 shadow-card sm:p-8">
          <h2 className="font-semibold">{t("studio.youtubeTitle")}</h2>
          <p className="mt-1 text-sm text-text-secondary">
            {t("studio.youtubeDesc")}
          </p>
          <form onSubmit={(e) => void handleYoutubeSubmit(e)} className="mt-4 flex flex-col gap-3 sm:flex-row">
            <input
              type="url"
              value={url}
              onChange={(e) => setUrl(e.target.value)}
              placeholder="https://www.youtube.com/watch?v=..."
              required
              className="w-full rounded-[10px] border border-border bg-base px-3 py-2 text-sm focus:border-primary focus:outline-none"
            />
            <button
              type="submit"
              disabled={submitting || jobActive}
              className="shrink-0 rounded-full bg-primary px-6 py-2 text-sm font-medium text-white transition-colors hover:bg-primary-hover disabled:opacity-60"
            >
              {submitting ? t("studio.starting") : t("studio.analyzeBtn")}
            </button>
          </form>
          {jobActive && job !== null && (
            <div className="mt-5">
              <ProgressBar label={stageLabel(t, job)} />
            </div>
          )}
        </section>
      )}

      {error && <ErrorText>{error}</ErrorText>}

      {recognition && <RecognitionResult recognition={recognition} />}
    </div>
  );
}
