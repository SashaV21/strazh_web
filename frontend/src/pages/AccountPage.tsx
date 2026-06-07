import { useEffect } from "react";
import { Link } from "react-router-dom";
import { useAuth } from "../auth/AuthContext";
import { isLimitedPlan, planLabel } from "../utils/plans";

const ROLE_LABELS: Record<string, string> = {
  trial_user: "Пробный пользователь",
  lawyer: "Юрист",
  lawyer_reviewer: "Юрист (ревьюер)",
  expert: "Эксперт",
  admin: "Администратор",
  reader: "Читатель",
};

const VERDICT_LABELS: Record<string, string> = {
  legal: "Законно",
  illegal: "Незаконно",
  consultation: "Консультация",
  unknown: "Не определено",
};

const FRAGMENT_LABELS: Record<string, string> = {
  bad: "Существенные недостатки",
  unfinished: "Не закончено",
  needs_explanation: "Требует пояснения",
  unknown: "Не определено",
};

export function AccountPage() {
  const { user, isOnTrialPlan, trialRemaining, hasPermission, refreshUser } = useAuth();

  useEffect(() => {
    refreshUser();
  }, [refreshUser]);

  if (!user) return null;

  const sub = user.subscription;
  const plan = sub?.plan ?? "trial";
  const limited = isLimitedPlan(sub);
  const summary = user.statistics_summary;

  return (
    <div className="page">
      <h1>Мой аккаунт</h1>

      <section className="card account-section">
        <h2>О пользователе</h2>
        <dl className="account-dl">
          <dt>Логин</dt>
          <dd>{user.username}</dd>
          <dt>Email</dt>
          <dd>{user.email}</dd>
          <dt>Роли</dt>
          <dd>
            {user.roles.length > 0
              ? user.roles.map((r) => ROLE_LABELS[r.name] ?? r.name).join(", ")
              : "—"}
          </dd>
          <dt>Регистрация</dt>
          <dd>{new Date(user.created_at).toLocaleString("ru-RU")}</dd>
          <dt>Email подтверждён</dt>
          <dd>{user.email_verified ? "Да" : "Нет"}</dd>
        </dl>
      </section>

      <section className="card account-section">
        <h2>Тариф и проверки</h2>
        <dl className="account-dl">
          <dt>Текущий тариф</dt>
          <dd>{planLabel(plan)}</dd>
          {limited && sub && (
            <>
              <dt>Использовано</dt>
              <dd>
                {sub.trial_checks_used} из {sub.trial_checks_limit ?? 5}
              </dd>
              <dt>Осталось проверок</dt>
              <dd>
                <strong className={trialRemaining === 0 ? "error" : ""}>
                  {trialRemaining ?? 0}
                </strong>
              </dd>
            </>
          )}
          {!limited && (
            <>
              <dt>Лимит проверок</dt>
              <dd>Без ограничений</dd>
            </>
          )}
        </dl>
        {isOnTrialPlan && trialRemaining === 0 && (
          <p className="error" style={{ marginTop: "0.75rem" }}>
            Пробные проверки закончились. Смену тарифа выполняет администратор.
            Напишите в Telegram{" "}
            <a href="https://t.me/sashoook121" target="_blank" rel="noreferrer">
              @sashoook121
            </a>
          </p>
        )}
        <div className="section-actions" style={{ marginTop: "1rem" }}>
          <Link to="/assistant" className="btn btn-primary">
            Новая проверка
          </Link>
          <Link to="/assistant/history" className="btn btn-ghost">
            История проверок
          </Link>
        </div>
      </section>

      <section className="card account-section">
        <h2>Статистика</h2>
        {summary ? (
          <>
            <div className="features-grid">
              <article className="card">
                <h2>{summary.total_checks}</h2>
                <p className="muted">Всего запросов на проверку</p>
              </article>
              <article className="card">
                <h2>{summary.pending_review}</h2>
                <p className="muted">На рассмотрении экспертом</p>
              </article>
            </div>
            {Object.keys(summary.by_ai_result).length > 0 && (
              <div style={{ marginTop: "1rem" }}>
                <h3 className="muted">По результатам</h3>
                <ul className="account-stats-list">
                  {Object.entries(summary.by_ai_result).map(([key, count]) => (
                    <li key={key}>
                      {VERDICT_LABELS[key] ?? key}: <strong>{count}</strong>
                    </li>
                  ))}
                </ul>
              </div>
            )}
            {Object.keys(summary.by_fragment_class).length > 0 && (
              <div style={{ marginTop: "1rem" }}>
                <h3 className="muted">По категориям фрагмента</h3>
                <ul className="account-stats-list">
                  {Object.entries(summary.by_fragment_class).map(([key, count]) => (
                    <li key={key}>
                      {FRAGMENT_LABELS[key] ?? key}: <strong>{count}</strong>
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </>
        ) : (
          <p className="muted">Загрузка…</p>
        )}
        {hasPermission("stats:read") && (
          <p style={{ marginTop: "1rem" }}>
            <Link to="/statistics">Подробная статистика и отчёты</Link>
          </p>
        )}
      </section>
    </div>
  );
}
