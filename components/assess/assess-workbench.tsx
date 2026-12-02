"use client";

import { useRef, useState } from "react";
import { AnimatePresence, motion, useReducedMotion } from "framer-motion";
import { CheckCircle2, AlertTriangle, XCircle, ArrowUpRight, ArrowDownRight } from "lucide-react";

import type { CibilCompareResponse, CibilDecision } from "@/lib/types";

import { AssessForm } from "./assess-form";
import { EmptySlip, ResultSkeleton } from "./result-states";

const DECISION_TONE: Record<CibilDecision["color"], { text: string; bg: string; border: string; bar: string; Icon: typeof CheckCircle2 }> = {
  good: { text: "text-band-good", bg: "bg-band-good-soft", border: "border-band-good", bar: "bg-band-good", Icon: CheckCircle2 },
  medium: { text: "text-band-medium", bg: "bg-band-medium-soft", border: "border-band-medium", bar: "bg-band-medium", Icon: AlertTriangle },
  high: { text: "text-band-high", bg: "bg-band-high-soft", border: "border-band-high", bar: "bg-band-high", Icon: XCircle },
};

function DecisionPanel({ decision }: { decision: CibilDecision }) {
  const tone = DECISION_TONE[decision.color];
  const score = Math.max(0, Math.min(100, decision.score));
  const Icon = tone.Icon;

  return (
    <article className={`overflow-hidden rounded-xl border-2 ${tone.border} ${tone.bg}`}>
      <div className="p-6 sm:p-7">
        <div className="flex items-start gap-3">
          <Icon aria-hidden className={`mt-0.5 h-8 w-8 shrink-0 ${tone.text}`} />
          <div>
            <p className={`kicker ${tone.text}`}>Decision</p>
            <h2 className={`mt-1 font-serif text-3xl leading-tight sm:text-4xl ${tone.text}`}>{decision.headline}</h2>
            <p className="mt-1 text-sm text-ink-muted">Predicted priority tier {decision.predicted_class}</p>
          </div>
        </div>
        <div className="mt-6" role="img" aria-label={`Score ${score} out of 100`}>
          <div className="flex items-baseline justify-between">
            <p className="kicker">Score</p>
            <p className={`num text-xl ${tone.text}`}>{score}/100</p>
          </div>
          <div className="mt-2 h-3 overflow-hidden rounded-full bg-paper">
            <div className={`h-full rounded-full ${tone.bar} transition-[width] duration-500 ease-out`} style={{ width: `${score}%` }} />
          </div>
        </div>
      </div>

      {decision.factors.length ? (
        <div className="border-t border-hairline bg-paper-raised px-6 py-5 sm:px-7">
          <p className="kicker">Why this result, factor by factor</p>
          <ul className="mt-3 space-y-4">
            {decision.factors.map((f) => {
              const good = f.tone === "good";
              const DirIcon = f.direction === "positive" ? ArrowUpRight : ArrowDownRight;
              return (
                <li key={f.field} className="flex items-start gap-3 text-sm">
                  <DirIcon aria-hidden className={`mt-0.5 h-4 w-4 shrink-0 ${good ? "text-band-good" : "text-band-high"}`} />
                  <div className="min-w-0">
                    <p className="font-medium text-ink">
                      {f.label}
                      <span className="ml-1.5 font-normal text-ink-muted">({typeof f.value === "number" ? f.value.toLocaleString() : f.value})</span>
                    </p>
                    <p className="mt-0.5 text-xs leading-relaxed text-ink-muted">{f.note}</p>
                  </div>
                </li>
              );
            })}
          </ul>
        </div>
      ) : null}

      {decision.band !== "approve" && decision.suggestions.length ? (
        <div className="border-t border-hairline px-6 py-5 sm:px-7">
          <p className="kicker">What would improve this</p>
          <ul className="mt-3 space-y-1.5 text-sm text-ink">
            {decision.suggestions.map((s, i) => (
              <li key={i} className="flex gap-2">
                <span aria-hidden className={`mt-1 h-1.5 w-1.5 shrink-0 rounded-full ${tone.bar}`} />
                <span>{s}</span>
              </li>
            ))}
          </ul>
        </div>
      ) : null}

      {decision.band === "approve" && decision.strengths.length ? (
        <div className="border-t border-hairline px-6 py-5 sm:px-7">
          <p className="kicker">What&apos;s keeping this strong</p>
          <ul className="mt-3 space-y-1.5 text-sm text-ink">
            {decision.strengths.map((s, i) => (
              <li key={i} className="flex gap-2">
                <span aria-hidden className={`mt-1 h-1.5 w-1.5 shrink-0 rounded-full ${tone.bar}`} />
                <span>{s}</span>
              </li>
            ))}
          </ul>
        </div>
      ) : null}
    </article>
  );
}

export function AssessWorkbench() {
  const [compare, setCompare] = useState<CibilCompareResponse | null>(null);
  const [status, setStatus] = useState<"idle" | "loading" | "error" | "done">("idle");
  const [run, setRun] = useState(0);
  const ref = useRef<HTMLDivElement>(null);
  const reduce = useReducedMotion();

  function handleResult(res: CibilCompareResponse) {
    setCompare(res);
    setStatus("done");
    setRun((n) => n + 1);
    if (window.matchMedia("(max-width: 1023px)").matches) ref.current?.scrollIntoView({ behavior: reduce ? "auto" : "smooth", block: "start" });
  }

  const result = compare;

  return (
    <div className="mx-auto grid max-w-7xl gap-8 px-4 py-10 sm:px-6 md:py-14 lg:grid-cols-[minmax(0,27rem)_minmax(0,1fr)] lg:gap-12">
      <AssessForm onStart={() => setStatus("loading")} onResult={handleResult} onError={() => setStatus("error")} />
      <div ref={ref} className="scroll-mt-24 space-y-6 lg:sticky lg:top-28 lg:self-start" aria-live="polite" aria-busy={status === "loading"}>
        <AnimatePresence mode="wait" initial={false}>
          {status === "loading" && !result ? (
            <ResultSkeleton key="skeleton" />
          ) : result ? (
            <motion.div key={run} className="space-y-6" initial={reduce ? false : { opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0 }} transition={{ duration: 0.35 }}>
              <DecisionPanel decision={result.decision} />

              <section className="rounded-xl border border-hairline bg-paper-raised p-5">
                <p className="kicker">Checked against two other models</p>
                <div className="mt-3 space-y-2.5">
                  {(["gradient_boosting", "xgboost", "random_forest"] as const).map((key) => (
                    <div key={key} className="flex items-center justify-between gap-3 border-t border-hairline pt-2.5 first:border-t-0 first:pt-0">
                      <span className="text-sm text-ink-muted">{key === "gradient_boosting" ? "Gradient Boosting" : key === "xgboost" ? "XGBoost" : "Random Forest"}</span>
                      <span className="text-sm">
                        <strong className="font-serif text-base">{result[key].priority_class}</strong>{" "}
                        <span className="text-muted-foreground">{(result[key].confidence * 100).toFixed(1)}%</span>
                      </span>
                    </div>
                  ))}
                </div>
              </section>

              <p className="px-1 text-xs leading-relaxed text-muted-foreground">
                Gender and marital status were not used to compute this result.{" "}
                <details className="inline">
                  <summary className="inline cursor-pointer select-none underline">Details</summary>{" "}
                  Fairness what-if: {result.fairness.gender} / {result.fairness.marital_status} → {result.fairness.current_priority}; switching gender → {result.fairness.other_gender_priority}; switching marital status → {result.fairness.other_marital_priority}. These are historical priority-label associations, not proof of fairness.
                </details>
              </p>
            </motion.div>
          ) : (
            <EmptySlip key="empty" error={status === "error"} />
          )}
        </AnimatePresence>
      </div>
    </div>
  );
}
