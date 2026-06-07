import { useEffect, useState } from "react";
import { api } from "../api/client";
import type { GeneratedReport, StatisticsSummary } from "../types";

export function StatisticsPage() {
  const [summary, setSummary] = useState<StatisticsSummary | null>(null);
  const [reports, setReports] = useState<GeneratedReport[]>([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    api.statisticsSummary().then(setSummary);
    api.listReports().then(setReports);
  }, []);

  async function generate() {
    setLoading(true);
    try {
      const report = await api.createReport();
      setReports((prev) => [report, ...prev]);
    } finally {
      setLoading(false);
    }
  }

  async function exportReport(id: string) {
    const res = await api.exportReport(id);
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `report-${id}.csv`;
    a.click();
    URL.revokeObjectURL(url);
  }

  return (
    <div className="page">
      <h1>Статистика</h1>
      {summary && (
        <div className="features-grid">
          <article className="card">
            <h2>{summary.total_checks}</h2>
            <p className="muted">Всего проверок</p>
          </article>
          <article className="card">
            <h2>{summary.pending_review}</h2>
            <p className="muted">На рассмотрении</p>
          </article>
        </div>
      )}
      <button
        type="button"
        className="btn btn-primary"
        onClick={generate}
        disabled={loading}
      >
        Сгенерировать отчёт
      </button>
      <div className="card-list" style={{ marginTop: "1.5rem" }}>
        {reports.map((r) => (
          <article key={r.id} className="card">
            <h3>{r.title}</h3>
            <pre className="muted-preview">{r.body}</pre>
            <button
              type="button"
              className="btn btn-ghost"
              onClick={() => exportReport(r.id)}
            >
              Экспорт CSV
            </button>
          </article>
        ))}
      </div>
    </div>
  );
}
