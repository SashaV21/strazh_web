import { Link } from "react-router-dom";

export function AdminHubPage() {
  return (
    <div className="page">
      <h1>Админ-панель</h1>
      <div className="features-grid">
        <Link to="/admin/blog" className="card feature-card">
          <h2>Блог</h2>
          <p className="muted">Редактирование записей</p>
        </Link>
        <Link to="/admin/knowledge" className="card feature-card">
          <h2>База знаний</h2>
          <p className="muted">Практика и материалы</p>
        </Link>
        <Link to="/admin/users" className="card feature-card">
          <h2>Тарифы</h2>
          <p className="muted">Пробный, базовый, про</p>
        </Link>
        <Link to="/admin/review" className="card feature-card">
          <h2>Очередь</h2>
          <p className="muted">Экспертная проверка</p>
        </Link>
      </div>
    </div>
  );
}
