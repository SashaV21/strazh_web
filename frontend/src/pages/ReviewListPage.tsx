import { FormEvent, useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { api } from "../api/client";
import type { Submission } from "../types";
import { SubmissionCard } from "../components/SubmissionCard";

export function ReviewListPage() {
  const [items, setItems] = useState<Submission[]>([]);

  useEffect(() => {
    api.reviewQueue(50, 0).then((r) => setItems(r.items));
  }, []);

  return (
    <div className="page">
      <h1>Список к рассмотрению</h1>
      <p className="muted">
        Заявки без достоверной оценки ИИ (не закончено / требует пояснения)
      </p>
      <div className="card-list">
        {items.map((s) => (
          <Link key={s.id} to={`/review-list/${s.id}`}>
            <SubmissionCard submission={s} />
          </Link>
        ))}
        {items.length === 0 && <p className="muted">Очередь пуста</p>}
      </div>
    </div>
  );
}

export function ReviewDetailPage() {
  const { id = "" } = useParams<{ id: string }>();
  const [submission, setSubmission] = useState<Submission | null>(null);
  const [finalResponse, setFinalResponse] = useState("");
  const [criteria, setCriteria] = useState("");
  const [score, setScore] = useState("");

  useEffect(() => {
    api.getReviewItem(id).then(setSubmission);
  }, [id]);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    await api.reviewFromQueue(id, finalResponse, {
      criteria,
      score,
    });
    const updated = await api.getReviewItem(id);
    setSubmission(updated);
  }

  if (!submission) return <div className="loading-screen">Загрузка…</div>;

  return (
    <div className="page">
      <Link to="/review-list">← К списку</Link>
      <h1>Оценка по шаблону</h1>
      <pre className="card muted-preview">{submission.raw_content?.slice(0, 500)}</pre>
      <form onSubmit={handleSubmit} className="form card">
        <label>
          Критерии
          <input value={criteria} onChange={(e) => setCriteria(e.target.value)} />
        </label>
        <label>
          Балл
          <input value={score} onChange={(e) => setScore(e.target.value)} />
        </label>
        <label>
          Заключение
          <textarea
            value={finalResponse}
            onChange={(e) => setFinalResponse(e.target.value)}
            rows={5}
            required
          />
        </label>
        <button type="submit" className="btn btn-primary">
          Сохранить оценку
        </button>
      </form>
    </div>
  );
}
