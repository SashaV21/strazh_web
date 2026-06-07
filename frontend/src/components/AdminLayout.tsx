import { NavLink, Outlet } from "react-router-dom";
import { useAuth } from "../auth/AuthContext";

export function AdminLayout() {
  const { user, logout } = useAuth();

  return (
    <div className="layout">
      <header className="header">
        <div className="header-inner">
          <NavLink to="/admin" className="brand">
            <span className="brand-icon">⚙</span>
            <span>
              <strong>Админ</strong>
              <small>Страж</small>
            </span>
          </NavLink>
          <nav className="nav">
            <NavLink to="/assistant" className="admin-back-link">
              ← В кабинет
            </NavLink>
            <NavLink to="/admin" end>
              Обзор
            </NavLink>
            <NavLink to="/admin/blog">Блог</NavLink>
            <NavLink to="/admin/knowledge">База знаний</NavLink>
            <NavLink to="/admin/users">Тарифы</NavLink>
            <NavLink to="/admin/review">Очередь</NavLink>
          </nav>
          <div className="user-bar">
            <span>{user?.username}</span>
            <button type="button" className="btn btn-ghost" onClick={() => logout()}>
              Выйти
            </button>
          </div>
        </div>
      </header>
      <main className="main">
        <Outlet />
      </main>
    </div>
  );
}
