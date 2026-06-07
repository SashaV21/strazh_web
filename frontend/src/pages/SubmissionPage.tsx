import { useCallback, useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { api } from "../api/client";
import { AnalysisResultCard } from "../components/AnalysisResultCard";
import { ExpertVerdictCard } from "../components/ExpertVerdictCard";
import { StatusBadge } from "../components/StatusBadge";
import { getReviewReason, VerdictBadge } from "../components/VerdictBadge";
import type { Submission } from "../types";

export function SubmissionPage() {
  const { id } = useParams<{ id: string }>();
  const [submission, setSubmission] = useState<Submission | null>(null);
  const [error, setError] = useState("");
  const [retrying, setRetrying] = useState(false);

  const load = useCallback(async () => {
    if (!id) return;
    try {
      const data = await api.getSubmission(id);
      setSubmission(data);
      setError("");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Ошибка загрузки");
    }
  }, [id]);

  useEffect(() => {
    load();
  }, [load]);

  useEffect(() => {
    if (!submission) return;
    if (submission.analysis_status === "done" || submission.analysis_status === "failed") {
      return;
    }
    const timer = setInterval(load, 3000);
    return () => clearInterval(timer);
  }, [submission?.analysis_status, load]);

  async function handleRetry() {
    if (!id) return;
    setRetrying(true);
    try {
      const data = await api.retrySubmission(id);
      setSubmission(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Ошибка повтора");
    } finally {
      setRetrying(false);
    }
  }

  if (!submission && !error) {
    return <p className="muted">Загрузка…</p>;
  }

  if (!submission) {
    return (
      <div className="page">
        <p className="error">{error}</p>
        <Link to="/submissions">← К списку</Link>
      </div>
    );
  }

  const reviewReason = getReviewReason(submission);

  return (
    <div className="page">
      <Link to="/submissions" className="back-link">
        ← К списку
      </Link>

      <div className="card detail-card">
        <div className="card-top">
          <StatusBadge status={submission.analysis_status} />
          {submission.ai_result && <VerdictBadge result={submission.ai_result} />}
          {reviewReason && <span className="badge badge-warn">{reviewReason}</span>}
          {submission.reviewed_by_expert && (
            <span className="badge badge-ok">Эксперт проверил</span>
          )}
        </div>

        <h2>Исходный текст</h2>
        <pre className="content-block">{submission.raw_content || "—"}</pre>

        {(submission.analysis_status === "pending" ||
          submission.analysis_status === "processing") && (
          <p className="info">Идёт AI-анализ, страница обновляется автоматически…</p>
        )}

        {(submission.structured_analysis || submission.ai_response) && (
          <>
            <h2>Ответ AI</h2>
            <AnalysisResultCard
              structured={submission.structured_analysis}
              aiResponse={submission.ai_response}
            />
          </>
        )}

        {submission.final_response && (
          <>
            <h2>Заключение эксперта</h2>
            <ExpertVerdictCard text={submission.final_response} />
          </>
        )}

        {submission.analysis_status === "failed" && (
          <button
            type="button"
            className="btn btn-primary"
            onClick={handleRetry}
            disabled={retrying}
          >
            {retrying ? "Повтор…" : "Повторить анализ"}
          </button>
        )}

        {error && <p className="error">{error}</p>}
      </div>
    </div>
  );
}
