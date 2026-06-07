import { NavLink, Outlet } from "react-router-dom";
import { useAuth } from "../auth/AuthContext";

export function LawyerLayout() {
  const { user, logout, trialRemaining, isAdmin, isLawyer, hasPermission } =
    useAuth();

  const showLawyerNav = isLawyer || isAdmin;
  const showTrialBadge = trialRemaining !== null;
  const showReview =
    hasPermission("review:list") || hasPermission("submission:review");
  const showBlog = hasPermission("blog:read") || isAdmin;
  const showKb = hasPermission("kb:read") || isAdmin;
  const showStats = hasPermission("stats:read") || isAdmin;

  return (
    <div className="layout">
      <header className="header">
        <div className="header-inner">
          <NavLink to="/assistant" className="brand">
            <span className="brand-icon">🛡</span>
            <span>
              <strong>Страж</strong>
              <small>{isAdmin ? "Администратор" : "Помощник юриста"}</small>
            </span>
          </NavLink>
          <nav className="nav">
            <NavLink to="/assistant">Помощник</NavLink>
            <NavLink to="/account">Аккаунт</NavLink>
            {showLawyerNav && (
              <>
                {showReview && <NavLink to="/review-list">К рассмотрению</NavLink>}
                {showBlog && <NavLink to="/blog">Блог</NavLink>}
                {showKb && <NavLink to="/knowledge">База знаний</NavLink>}
                {showStats && <NavLink to="/statistics">Статистика</NavLink>}
              </>
            )}
            {isAdmin && <NavLink to="/admin">Админ</NavLink>}
          </nav>
          <div className="user-bar">
            {showTrialBadge && (
              <span className="trial-badge">Осталось проверок: {trialRemaining}</span>
            )}
            <NavLink to="/account" className="muted user-link">
              {user?.username}
            </NavLink>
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
