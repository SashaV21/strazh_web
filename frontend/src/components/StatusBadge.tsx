import type { AnalysisStatus } from "../types";

const labels: Record<AnalysisStatus, string> = {
  pending: "Ожидает",
  processing: "Анализ…",
  done: "Готово",
  failed: "Ошибка",
};

export function StatusBadge({ status }: { status: AnalysisStatus }) {
  return <span className={`badge badge-${status}`}>{labels[status]}</span>;
}
