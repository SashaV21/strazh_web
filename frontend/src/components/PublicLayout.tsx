import { NavLink, Outlet } from "react-router-dom";
import { useAuth } from "../auth/AuthContext";

export function PublicLayout() {
  const { user, isEmailVerified } = useAuth();

  return (
    <div className="layout public-layout">
      <header className="header">
        <div className="header-inner">
          <NavLink to="/" className="brand">
            <span className="brand-icon">🛡</span>
            <span>
              <strong>Страж</strong>
              <small>Проверка рекламы</small>
            </span>
          </NavLink>
          <nav className="nav" />
          <div className="user-bar">
            {user && isEmailVerified ? (
              <NavLink to="/assistant" className="btn btn-primary btn-sm">
                Помощник
              </NavLink>
            ) : (
              <>
                <NavLink to="/login">Войти</NavLink>
                <NavLink to="/register" className="btn btn-primary btn-sm">
                  Регистрация
                </NavLink>
              </>
            )}
          </div>
        </div>
      </header>
      <main className="main">
        <Outlet />
      </main>
      <footer className="site-footer">
        <div className="footer-inner">
          <NavLink to="/login">Войти</NavLink>
          <NavLink to="/register">Регистрация</NavLink>
        </div>
      </footer>
    </div>
  );
}
