import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { api } from "../api/client";
import type { Submission } from "../types";
import { FragmentResultView } from "../components/FragmentResultView";
import { StatusBadge } from "../components/StatusBadge";
import { ExpertVerdictCard } from "../components/ExpertVerdictCard";
import { AnalysisResultCard } from "../components/AnalysisResultCard";

export function AssistantCheckPage() {
  const { id } = useParams<{ id: string }>();
  const [submission, setSubmission] = useState<Submission | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!id) return;
    let cancelled = false;

    async function load() {
      try {
        const data = await api.getSubmission(id!);
        if (!cancelled) setSubmission(data);
      } catch (err) {
        if (!cancelled) setError(err instanceof Error ? err.message : "Ошибка");
      }
    }

    load();
    const timer = setInterval(load, 3000);
    return () => {
      cancelled = true;
      clearInterval(timer);
    };
  }, [id]);

  useEffect(() => {
    if (
      !submission ||
      submission.analysis_status === "done" ||
      submission.analysis_status === "failed"
    ) {
      return;
    }
  }, [submission?.analysis_status]);

  if (error) return <p className="error">{error}</p>;
  if (!submission) return <div className="loading-screen">Загрузка…</div>;

  const done = submission.analysis_status === "done";
  const processing =
    submission.analysis_status === "pending" ||
    submission.analysis_status === "processing";
  const useFragmentView =
    Boolean(submission.fragment_class) &&
    !(
      submission.fragment_class === "unfinished" &&
      submission.ai_result === "legal"
    );

  return (
    <div className="page">
      <div className="page-header">
        <h1>Результат проверки</h1>
        <StatusBadge status={submission.analysis_status} />
      </div>

      {processing && <p className="muted">Проверка выполняется…</p>}

      {done && useFragmentView && (
        <FragmentResultView submission={submission} />
      )}
      {done && !useFragmentView && (
        <AnalysisResultCard
          structured={submission.structured_analysis}
          aiResponse={submission.ai_response}
        />
      )}

      {submission.analysis_status === "failed" && (
        <p className="error">
          Ошибка анализа.{" "}
          <button
            type="button"
            className="btn btn-ghost"
            onClick={async () => {
              const updated = await api.retrySubmission(submission.id);
              setSubmission(updated);
            }}
          >
            Повторить
          </button>
        </p>
      )}

      {submission.final_response && (
        <ExpertVerdictCard text={submission.final_response} />
      )}

      {done && (
        <div className="hero-actions" style={{ marginTop: "1.5rem" }}>
          <Link to="/assistant" className="btn btn-primary">
            Новая проверка
          </Link>
        </div>
      )}
    </div>
  );
}
