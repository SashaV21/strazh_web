import { FormEvent, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { api } from "../api/client";
import { useAuth } from "../auth/AuthContext";

const TELEGRAM_URL = "https://t.me/sashoook121";

type InputMode = "text" | "file" | "photo";

export function AssistantPage() {
  const navigate = useNavigate();
  const { trialRemaining, isTrial, refreshUser, user } = useAuth();
  const trialLimit = user?.subscription?.trial_checks_limit ?? 5;
  const [text, setText] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [mode, setMode] = useState<InputMode>("text");
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");

  const trialExhausted = isTrial && trialRemaining === 0;

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setError("");
    if (trialExhausted) {
      setError("Пробные попытки закончились");
      return;
    }
    setSubmitting(true);
    try {
      let created;
      if ((mode === "file" || mode === "photo") && file) {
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
      await refreshUser();
      navigate(`/assistant/checks/${created.id}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Ошибка отправки");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="page">
      {isTrial && trialRemaining !== null && !trialExhausted && (
        <div className="trial-banner card">
          Пробный тариф — осталось проверок: <strong>{trialRemaining}</strong> из{" "}
          {trialLimit}
        </div>
      )}

      {trialExhausted && (
        <div className="trial-exhausted card">
          <h2>Пробные попытки закончились</h2>
          <p>
            Вы использовали все 5 проверок базового тарифа. Для продолжения работы
            необходимо приобрести тариф.
          </p>
          <p>
            Свяжитесь с нами в Telegram:{" "}
            <a href={TELEGRAM_URL} target="_blank" rel="noreferrer">
              @sashoook121
            </a>
          </p>
          <Link to="/subscription" className="btn btn-primary">
            Тарифы
          </Link>
        </div>
      )}

      <section className="card create-card">
        <h1>Помощник</h1>
        <p className="muted">
          Проверка текста на соответствие закону о рекламе и грамматику. Вставьте
          текст, загрузите PDF/DOCX или сфотографируйте объявление.
        </p>
        <div className="tabs">
          <button
            type="button"
            className={mode === "text" ? "tab active" : "tab"}
            onClick={() => setMode("text")}
          >
            Вставить текст
          </button>
          <button
            type="button"
            className={mode === "file" ? "tab active" : "tab"}
            onClick={() => setMode("file")}
          >
            Загрузить файл
          </button>
          <button
            type="button"
            className={mode === "photo" ? "tab active" : "tab"}
            onClick={() => setMode("photo")}
          >
            Фото
          </button>
        </div>
        <form onSubmit={handleSubmit} className="form">
          {mode === "text" ? (
            <label>
              Текст фрагмента
              <textarea
                value={text}
                onChange={(e) => setText(e.target.value)}
                rows={6}
                placeholder="Вставьте текст для проверки…"
                disabled={trialExhausted}
              />
            </label>
          ) : (
            <label>
              {mode === "photo" ? "Снимок (PNG, JPG)" : "Файл (PNG, JPG, PDF, DOCX)"}
              <input
                type="file"
                accept={mode === "photo" ? "image/*" : "image/*,.pdf,.docx"}
                capture={mode === "photo" ? "environment" : undefined}
                onChange={(e) => setFile(e.target.files?.[0] ?? null)}
                disabled={trialExhausted}
              />
            </label>
          )}
          {error && <p className="error">{error}</p>}
          <button
            type="submit"
            className="btn btn-primary"
            disabled={submitting || trialExhausted}
          >
            {submitting ? "Проверка…" : "Проверить"}
          </button>
        </form>
      </section>

      <p className="muted">
        <Link to="/assistant/history">История проверок</Link>
      </p>
    </div>
  );
}
