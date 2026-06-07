import { FormEvent, useCallback, useEffect, useState } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";
import { api } from "../api/client";
import { useAuth } from "../auth/AuthContext";

export function VerifyEmailPage() {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const { isEmailVerified, refreshUser, user, logout, selectPlan } = useAuth();
  const [code, setCode] = useState("");
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const goToTrialAssistant = useCallback(async () => {
    await selectPlan("trial");
    await refreshUser();
    navigate("/assistant", { replace: true });
  }, [selectPlan, refreshUser, navigate]);

  useEffect(() => {
    const token = searchParams.get("token");
    if (!token) return;
    api
      .verifyEmail(token)
      .then(async () => {
        setMessage("Email подтверждён");
        await refreshUser();
        await goToTrialAssistant();
      })
      .catch((e) => setError(e instanceof Error ? e.message : "Ошибка"));
  }, [searchParams, refreshUser, goToTrialAssistant]);

  async function submitCode(e: FormEvent) {
    e.preventDefault();
    setError("");
    setSubmitting(true);
    try {
      await api.verifyEmailCode(code.trim());
      setMessage("Email подтверждён");
      await refreshUser();
      await goToTrialAssistant();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Неверный код");
    } finally {
      setSubmitting(false);
    }
  }

  async function resend() {
    setError("");
    try {
      await api.resendVerification();
      setMessage("Код отправлен на вашу почту");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Ошибка");
    }
  }

  async function handleLogout() {
    await logout();
    navigate("/", { replace: true });
  }

  if (isEmailVerified) {
    return (
      <div className="auth-page">
        <div className="auth-card card">
          <h1>Email подтверждён</h1>
          <p className="muted">Базовый тариф: 5 пробных проверок</p>
          <button type="button" className="btn btn-primary" onClick={() => goToTrialAssistant()}>
            Перейти к помощнику
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="auth-page">
      <div className="auth-card card">
        <h1>Подтвердите email</h1>
        <p className="muted">
          Мы отправили 6-значный код на <strong>{user?.email}</strong>. Введите его
          ниже или перейдите по ссылке из письма.
        </p>
        {message && <p className="success">{message}</p>}
        {error && <p className="error">{error}</p>}
        <form onSubmit={submitCode} className="form">
          <label>
            Код из письма
            <input
              value={code}
              onChange={(e) => setCode(e.target.value)}
              placeholder="123456"
              maxLength={8}
              required
            />
          </label>
          <button type="submit" className="btn btn-primary" disabled={submitting}>
            {submitting ? "Проверка…" : "Подтвердить"}
          </button>
        </form>
        <p style={{ marginTop: "0.75rem" }}>
          <button type="button" className="btn btn-ghost" onClick={resend}>
            Отправить код снова
          </button>
        </p>
        <div className="auth-footer" style={{ marginTop: "1rem" }}>
          <button type="button" className="btn btn-ghost" onClick={handleLogout}>
            Выйти
          </button>
        </div>
      </div>
    </div>
  );
}
