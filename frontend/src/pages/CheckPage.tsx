import { FormEvent, useState } from "react";
import { useNavigate, useOutletContext } from "react-router-dom";
import { api } from "../api/client";

interface OutletContext {
  refreshPendingCount?: () => void;
}

export function CheckPage() {
  const navigate = useNavigate();
  const { refreshPendingCount } = useOutletContext<OutletContext>() ?? {};
  const [text, setText] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");
  const [mode, setMode] = useState<"text" | "file">("text");

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setError("");
    setSubmitting(true);
    try {
      let created;
      if (mode === "file" && file) {
        created = await api.createSubmissionFile(file);
      } else if (text.trim()) {
        created = await api.createSubmissionText(text.trim());
      } else {
        setError("Введите текст или выберите файл");
        setSubmitting(false);
        return;
      }
      setText("");
      setFile(null);
      refreshPendingCount?.();
      navigate(`/submissions/${created.id}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Ошибка отправки");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="page">
      <section className="card create-card">
        <h1>Новая проверка</h1>
        <p className="muted">
          Отправьте текст объявления или файл (изображение / PDF). AI-анализ займёт
          15–35 секунд.
        </p>
        <div className="tabs">
          <button
            type="button"
            className={mode === "text" ? "tab active" : "tab"}
            onClick={() => setMode("text")}
          >
            Текст
          </button>
          <button
            type="button"
            className={mode === "file" ? "tab active" : "tab"}
            onClick={() => setMode("file")}
          >
            Файл
          </button>
        </div>
        <form onSubmit={handleSubmit} className="form">
          {mode === "text" ? (
            <label>
              Текст объявления
              <textarea
                value={text}
                onChange={(e) => setText(e.target.value)}
                rows={6}
                placeholder="Вставьте текст рекламного объявления…"
              />
            </label>
          ) : (
            <label>
              Файл (PNG, JPG, PDF)
              <input
                type="file"
                accept="image/*,.pdf"
                onChange={(e) => setFile(e.target.files?.[0] ?? null)}
              />
            </label>
          )}
          {error && <p className="error">{error}</p>}
          <button type="submit" className="btn btn-primary" disabled={submitting}>
            {submitting ? "Отправка…" : "Проверить"}
          </button>
        </form>
      </section>
    </div>
  );
}
