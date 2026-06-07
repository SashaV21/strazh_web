import { FormEvent, useCallback, useEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api/client";
import { AnalysisResultCard } from "../components/AnalysisResultCard";
import { StatusBadge } from "../components/StatusBadge";
import { getReviewReason, VerdictBadge } from "../components/VerdictBadge";
import type { Submission } from "../types";

const FILTERS: { value: string; label: string }[] = [
  { value: "", label: "Все" },
  { value: "consultation", label: "Консультация" },
  { value: "unknown", label: "Не распознано" },
  { value: "illegal", label: "Незаконно" },
  { value: "legal", label: "Законно" },
];

export function AdminReviewPage() {
  const [items, setItems] = useState<Submission[]>([]);
  const [selected, setSelected] = useState<Submission | null>(null);
  const [verdict, setVerdict] = useState("");
  const [filter, setFilter] = useState("");
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");
  const panelRef = useRef<HTMLDivElement>(null);

  const load = useCallback(async () => {
    setLoading(true);
    try {
      const data = await api.adminReviewQueue(50, 0, filter || undefined);
      setItems(data.items);
      setSelected((current) =>
        current && data.items.some((item) => item.id === current.id)
          ? data.items.find((item) => item.id === current.id) ?? null
          : null,
      );
      setError("");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Ошибка загрузки");
    } finally {
      setLoading(false);
    }
  }, [filter]);

  useEffect(() => {
    load();
  }, [load]);

  function selectItem(item: Submission) {
    setSelected(item);
    setVerdict("");
    panelRef.current?.scrollIntoView({ behavior: "smooth", block: "start" });
  }

  async function handleReview(e: FormEvent) {
    e.preventDefault();
    if (!selected || !verdict.trim()) return;
    setSubmitting(true);
    setError("");
    try {
      await api.adminReviewSubmission(selected.id, verdict.trim());
      setItems((prev) => prev.filter((s) => s.id !== selected.id));
      setSelected(null);
      setVerdict("");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Ошибка сохранения");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="page admin-page">
      <p>
        <Link to="/admin" className="muted">
          ← Обзор админки
        </Link>
      </p>
      <div className="section-head">
        <div>
          <h1>Экспертная очередь</h1>
          <p className="muted">Заявки, требующие проверки экспертом</p>
        </div>
        <div className="filter-bar">
          {FILTERS.map((item) => (
            <button
              key={item.value || "all"}
              type="button"
              className={filter === item.value ? "tab active" : "tab"}
              onClick={() => setFilter(item.value)}
            >
              {item.label}
            </button>
          ))}
        </div>
      </div>

      {loading ? (
        <p className="muted">Загрузка…</p>
      ) : items.length === 0 ? (
        <div className="empty-state card">
          <p>Очередь пуста</p>
        </div>
      ) : (
        <div className="admin-grid">
          <div className="queue-list">
            {items.map((item) => {
              const reason = getReviewReason(item);
              return (
                <button
                  key={item.id}
                  type="button"
                  className={
                    selected?.id === item.id ? "queue-item active" : "queue-item"
                  }
                  onClick={() => selectItem(item)}
                >
                  <div className="card-top">
                    <StatusBadge status={item.analysis_status} />
                    {item.ai_result && <VerdictBadge result={item.ai_result} />}
                    {reason && <span className="badge badge-warn">{reason}</span>}
                  </div>
                  <span className="queue-preview">
                    {(item.raw_content || "").slice(0, 80)}…
                  </span>
                </button>
              );
            })}
          </div>

          {selected && (
            <div className="card review-panel" ref={panelRef}>
              <div className="section-head">
                <h2>Рассмотрение</h2>
                <Link to={`/assistant/checks/${selected.id}`}>Открыть полностью</Link>
              </div>
              <pre className="content-block">{selected.raw_content}</pre>
              {selected.structured_analysis || selected.ai_response ? (
                <>
                  <h3>Ответ AI</h3>
                  <AnalysisResultCard
                    structured={selected.structured_analysis}
                    aiResponse={selected.ai_response}
                  />
                </>
              ) : null}
              <form onSubmit={handleReview} className="form">
                <label>
                  Заключение эксперта
                  <textarea
                    value={verdict}
                    onChange={(e) => setVerdict(e.target.value)}
                    rows={5}
                    placeholder="Ваш комментарий для пользователя…"
                    required
                  />
                </label>
                {error && <p className="error">{error}</p>}
                <button type="submit" className="btn btn-primary" disabled={submitting}>
                  {submitting ? "Сохранение…" : "Сохранить заключение"}
                </button>
              </form>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
