import type { AnalysisResult } from "../types";

const LABELS: Record<AnalysisResult, string> = {
  legal: "Законно",
  illegal: "Незаконно",
  consultation: "Требуется консультация",
  unknown: "Не определено",
};

const CLASS_NAMES: Record<AnalysisResult, string> = {
  legal: "verdict-legal",
  illegal: "verdict-illegal",
  consultation: "verdict-consultation",
  unknown: "verdict-unknown",
};

export function VerdictBadge({ result }: { result: AnalysisResult }) {
  return (
    <span className={`verdict-badge ${CLASS_NAMES[result]}`}>
      {LABELS[result]}
    </span>
  );
}

export function getReviewReason(submission: {
  analysis_status: string;
  ai_result: AnalysisResult | null;
  suspicious: boolean;
}): string | null {
  if (submission.analysis_status === "failed") return "Ошибка анализа";
  if (submission.ai_result === "consultation") return "Консультация";
  if (submission.ai_result === "unknown") return "Формат не распознан";
  if (submission.suspicious) return "На проверку";
  return null;
}
