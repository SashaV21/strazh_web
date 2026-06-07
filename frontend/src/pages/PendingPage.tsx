import { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api/client";
import { SubmissionCard } from "../components/SubmissionCard";

export function PendingPage() {
  const [submissions, setSubmissions] = useState<Awaited<
    ReturnType<typeof api.listSubmissions>
  >["items"]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const load = useCallback(async () => {
    setLoading(true);
    try {
      const data = await api.listSubmissions(20, 0, "pending_review");
      setSubmissions(data.items);
      setError("");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Ошибка загрузки");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  return (
    <div className="page">
      <div className="section-head">
        <h1>Отправленные на рассмотрение</h1>
        <button type="button" className="btn btn-ghost" onClick={load}>
          Обновить
        </button>
      </div>
      <p className="muted">
        Заявки, которые требуют экспертной оценки или ещё не получили заключение.
      </p>

      {loading ? (
        <p className="muted">Загрузка…</p>
      ) : error ? (
        <p className="error">{error}</p>
      ) : submissions.length === 0 ? (
        <div className="empty-state card">
          <p>Нет заявок на рассмотрении</p>
          <Link to="/check" className="btn btn-primary">
            Создать проверку
          </Link>
        </div>
      ) : (
        <div className="grid">
          {submissions.map((s) => (
            <SubmissionCard key={s.id} submission={s} />
          ))}
        </div>
      )}
    </div>
  );
}
