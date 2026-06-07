import { useCallback, useEffect, useState } from "react";
import { NavLink, Outlet } from "react-router-dom";
import { api } from "../api/client";
import { useAuth } from "../auth/AuthContext";

export function AppLayout() {
  const { user, logout, canReview } = useAuth();
  const [pendingCount, setPendingCount] = useState(0);

  const loadPendingCount = useCallback(async () => {
    try {
      const data = await api.pendingCount();
      setPendingCount(data.count);
    } catch {
      setPendingCount(0);
    }
  }, []);

  useEffect(() => {
    loadPendingCount();
    const timer = setInterval(loadPendingCount, 30000);
    return () => clearInterval(timer);
  }, [loadPendingCount]);

  return (
    <div className="layout">
      <header className="header">
        <div className="header-inner">
          <NavLink to="/check" className="brand">
            <span className="brand-icon">🛡</span>
            <span>
              <strong>Страж</strong>
              <small>Проверка рекламы</small>
            </span>
          </NavLink>
          <nav className="nav">
            <NavLink to="/check">Проверить</NavLink>
            <NavLink to="/submissions">Мои заявки</NavLink>
            <NavLink to="/pending" className="nav-with-badge">
              На рассмотрении
              {pendingCount > 0 && (
                <span className="nav-badge">{pendingCount}</span>
              )}
            </NavLink>
            <NavLink to="/knowledge">База знаний</NavLink>
            <NavLink to="/about">О нас</NavLink>
            {canReview && (
              <NavLink to="/admin/review">Экспертная очередь</NavLink>
            )}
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
        <Outlet context={{ refreshPendingCount: loadPendingCount }} />
      </main>
    </div>
  );
}
