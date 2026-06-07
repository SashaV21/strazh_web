import { Link } from "react-router-dom";
import { useAuth } from "../auth/AuthContext";

export function LandingPage() {
  const { user, isEmailVerified } = useAuth();
  const tryHref = user
    ? isEmailVerified
      ? "/assistant"
      : "/verify-email"
    : "/register";

  return (
    <div className="page landing-page">
      <section className="hero">
        <p className="hero-kicker">Проверка рекламы перед публикацией</p>
        <h1>Страж — помощник по рекламным материалам</h1>
        <p className="hero-lead">
          Автоматическая проверка текста на соответствие закону о рекламе, оценка
          качества формулировок и при необходимости — заключение эксперта.
        </p>
        <div className="hero-actions">
          <Link to={tryHref} className="btn btn-primary btn-lg">
            Попробовать
          </Link>
          <Link to="/login" className="btn btn-ghost btn-lg">
            Уже есть аккаунт
          </Link>
        </div>
      </section>

      <section className="features-grid">
        <article className="card feature-card">
          <h2>Помощник</h2>
          <p className="muted">
            Вставьте текст, загрузите файл или сфотографируйте объявление.
          </p>
        </article>
        <article className="card feature-card">
          <h2>Базовый тариф</h2>
          <p className="muted">5 бесплатных проверок для новых пользователей.</p>
        </article>
        <article className="card feature-card">
          <h2>Для юриста</h2>
          <p className="muted">Очередь на рассмотрение, блог, база знаний и отчёты.</p>
        </article>
      </section>
    </div>
  );
}
