import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api/client";
import type { Submission } from "../types";
import { SubmissionCard } from "../components/SubmissionCard";

export function AssistantHistoryPage() {
  const [items, setItems] = useState<Submission[]>([]);

  useEffect(() => {
    api.listSubmissions(50, 0).then((r) => setItems(r.items));
  }, []);

  return (
    <div className="page">
      <h1>История проверок</h1>
      <div className="card-list">
        {items.map((s) => (
          <SubmissionCard key={s.id} submission={s} />
        ))}
        {items.length === 0 && <p className="muted">Проверок пока нет</p>}
      </div>
      <Link to="/assistant" className="btn btn-ghost">
        ← К помощнику
      </Link>
    </div>
  );
}
