import type { StructuredAnalysis } from "../types";
import { VerdictBadge } from "./VerdictBadge";

function parseLegacyAnalysis(aiResponse: string): StructuredAnalysis | null {
  const resultMatch = aiResponse.match(/РЕЗУЛЬТАТ:\s*(.+)/i);
  if (!resultMatch) return null;

  const raw = resultMatch[1].trim().toLowerCase();
  let result: StructuredAnalysis["result"] = "unknown";
  if (raw.includes("консультация")) result = "consultation";
  else if (raw.includes("незаконно")) result = "illegal";
  else if (raw.includes("законно")) result = "legal";

  const commentMatch = aiResponse.match(
    /КОММЕНТАРИЙ:\s*(.+?)(?:\n\s*ЗАКОНЫ:|$)/is,
  );
  const commentRaw = commentMatch?.[1]?.trim() ?? "";
  const comment = commentRaw
    .replace(/\s*ФОРМА[ТЛ][A-ZА-Яa-zа-я]*:?\s*$/i, "")
    .replace(/\s*ЗАКОНЫ:.*$/is, "")
    .trim();

  const lawsMatch = aiResponse.match(/ЗАКОНЫ:\s*([^\n]+)/i);
  let laws = lawsMatch
    ? lawsMatch[1]
        .split("|")
        .map((law) => law.trim())
        .filter(Boolean)
        .map((title) => ({ title, url: null }))
    : [];

  if (laws.length === 0) {
    const mentions = commentRaw.match(
      /(?:ст\.?\s*\d+(?:\.\d+)?(?:\s*(?:УК|КоАП|ГК|ФЗ)(?:\s*РФ)?)?|статья\s+\d+[^|,\n]*)/gi,
    );
    if (mentions) {
      laws = [...new Set(mentions.map((m) => m.trim()))].map((title) => ({
        title,
        url: null,
      }));
    }
  }

  return {
    result,
    comment,
    laws,
    raw_answer: aiResponse,
  };
}

export function AnalysisResultCard({
  structured,
  aiResponse,
}: {
  structured: StructuredAnalysis | null;
  aiResponse: string | null;
}) {
  const analysis =
    structured ?? (aiResponse ? parseLegacyAnalysis(aiResponse) : null);

  if (!analysis) {
    return (
      <div className="analysis-card analysis-card-empty">
        <p className="muted">Ответ AI пока недоступен</p>
      </div>
    );
  }

  const comment = analysis.comment
    .replace(/\s*ФОРМА[ТЛ][A-ZА-Яa-zа-я]*:?\s*$/i, "")
    .trim();

  return (
    <div className="analysis-card">
      <div className="analysis-card-header">
        <VerdictBadge result={analysis.result} />
      </div>

      {comment && (
        <section className="analysis-section">
          <h3>Комментарий</h3>
          <p>{comment}</p>
        </section>
      )}

      {analysis.laws.length > 0 && (
        <section className="analysis-section">
          <h3>Применимые нормы</h3>
          <ul className="law-list">
            {analysis.laws.map((law) => (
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
        </section>
      )}
    </div>
  );
}
