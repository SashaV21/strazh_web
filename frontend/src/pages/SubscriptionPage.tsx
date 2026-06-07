import { useState } from "react";
import { Navigate, useNavigate } from "react-router-dom";
import { useAuth } from "../auth/AuthContext";
import type { SubscriptionPlan } from "../types";
import { PLAN_DESCRIPTIONS, planLabel } from "../utils/plans";

export function SubscriptionPage() {
  const { isEmailVerified, isAdmin, selectPlan, user, loading } = useAuth();
  const navigate = useNavigate();
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");

  if (!loading && !user) return <Navigate to="/login" replace />;
  if (!loading && user && !isEmailVerified)
    return <Navigate to="/verify-email" replace />;

  async function choose(plan: SubscriptionPlan) {
    setSubmitting(true);
    setError("");
    try {
      await selectPlan(plan);
      navigate("/assistant", { replace: true });
    } catch (err) {
      setError(err instanceof Error ? err.message : "Ошибка");
    } finally {
      setSubmitting(false);
    }
  }

  const plans: SubscriptionPlan[] = isAdmin
    ? ["trial", "basic", "pro"]
    : ["trial"];

  return (
    <div className="auth-page">
      <div className="auth-card card subscription-card">
        <h1>Выберите тариф</h1>
        <p className="muted">
          {isAdmin
            ? "Только тариф «Пробный» ограничен 5 проверками"
            : "Смена тарифа доступна только администратору"}
        </p>
        {error && <p className="error">{error}</p>}
        <div className="plan-grid">
          {plans.map((plan) => (
            <button
              key={plan}
              type="button"
              className="card plan-card"
              disabled={submitting}
              onClick={() => choose(plan)}
            >
              <h2>{planLabel(plan)}</h2>
              <p>{PLAN_DESCRIPTIONS[plan]}</p>
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}
