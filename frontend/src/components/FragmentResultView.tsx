import type { Submission } from "../types";
import { FRAGMENT_CLASS_LABELS } from "../utils/labels";
import { AnalysisResultCard } from "./AnalysisResultCard";

interface Props {
  submission: Submission;
}

export function FragmentResultView({ submission }: Props) {
  const cls = submission.fragment_class;
  const summary = submission.structured_analysis;
  const result = submission.ai_result ?? summary?.result ?? "unknown";
  const resultLabel: Record<string, string> = {
    legal: "Законно",
    illegal: "Незаконно",
    consultation: "Требуется консультация",
    unknown: "Не определено",
  };
  if (!cls) {
    return (
      <AnalysisResultCard
        structured={submission.structured_analysis}
        aiResponse={submission.ai_response}
      />
    );
  }

  return (
    <div className={`fragment-result fragment-${cls}`}>
      <div className="fragment-class-badge">{FRAGMENT_CLASS_LABELS[cls]}</div>

      {cls === "bad" && (
        <p className="muted">
          Объявление содержит существенные недостатки — подробный разбор не требуется.
        </p>
      )}

      {cls === "unfinished" && (
        <>
          {submission.fragment_description && (
            <section>
              <h3>Описание</h3>
              <p>{submission.fragment_description}</p>
            </section>
          )}
          {submission.task_name && (
            <section>
              <h3>Задача</h3>
              <p>{submission.task_name}</p>
            </section>
          )}
        </>
      )}

      {cls === "needs_explanation" && submission.task_name && (
        <section>
          <h3>Задача</h3>
          <p>{submission.task_name}</p>
        </section>
      )}

      {submission.report_tier === "extended" && (
        <AnalysisResultCard
          structured={submission.structured_analysis}
          aiResponse={submission.ai_response}
        />
      )}

      {submission.report_tier === "brief" && submission.structured_analysis && (
        <section className="analysis-section brief-report">
          <h3>Краткий отчёт</h3>
          <p>{resultLabel[result] ?? "Не определено"}</p>
          {summary.comment && <p className="muted">{summary.comment}</p>}
          {summary.laws.length > 0 && (
            <>
              <h4>Применимые нормы</h4>
              <ul className="law-list">
                {summary.laws.map((law) => (
                  <li key={law.title}>
                    <span>{law.title}</span>
                    {law.url ? (
                      <a href={law.url} target="_blank" rel="noreferrer">
                        Открыть ↗
                      </a>
                    ) : (
                      <span className="muted">Ссылка не найдена</span>
                    )}
                  </li>
                ))}
              </ul>
            </>
          )}
        </section>
      )}
    </div>
  );
}
