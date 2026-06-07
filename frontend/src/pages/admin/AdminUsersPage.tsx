import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../../api/client";
import { useAuth } from "../../auth/AuthContext";
import type { AdminUser, Role, SubscriptionPlan } from "../../types";
import { ADMIN_PLAN_OPTIONS, isLimitedPlan, planLabel } from "../../utils/plans";

export function AdminUsersPage() {
  const { user: currentUser, refreshUser } = useAuth();
  const [users, setUsers] = useState<AdminUser[]>([]);
  const [roles, setRoles] = useState<Role[]>([]);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [savingId, setSavingId] = useState<string | null>(null);
  const [roleSelection, setRoleSelection] = useState<Record<string, string>>({});

  async function load() {
    const [usersData, rolesData] = await Promise.all([
      api.adminListUsers(100, 0),
      api.adminListRoles(),
    ]);
    setUsers(usersData.items);
    setRoles(rolesData);
  }

  useEffect(() => {
    load().catch((e) => setError(e instanceof Error ? e.message : "Ошибка"));
  }, []);

  async function addRole(user: AdminUser, roleId: string) {
    if (!roleId) return;
    setSavingId(user.id);
    setError("");
    try {
      const roleIds = [...new Set([...user.roles.map((r) => r.id), roleId])];
      const updated = await api.adminSetUserRoles(user.id, roleIds);
      setUsers((prev) => prev.map((u) => (u.id === updated.id ? (updated as AdminUser) : u)));
      setRoleSelection((prev) => ({ ...prev, [user.id]: "" }));
      if (currentUser?.id === updated.id) {
        await refreshUser();
      }
      setMessage(`Роль добавлена: ${updated.username}`);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Ошибка");
    } finally {
      setSavingId(null);
    }
  }

  async function removeRole(user: AdminUser, roleId: string) {
    setSavingId(user.id);
    setError("");
    try {
      const roleIds = user.roles.filter((r) => r.id !== roleId).map((r) => r.id);
      const updated = await api.adminSetUserRoles(user.id, roleIds);
      setUsers((prev) => prev.map((u) => (u.id === updated.id ? (updated as AdminUser) : u)));
      if (currentUser?.id === updated.id) {
        await refreshUser();
      }
      setMessage(`Роль убрана: ${updated.username}`);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Ошибка");
    } finally {
      setSavingId(null);
    }
  }

  async function changePlan(
    user: AdminUser,
    plan: SubscriptionPlan,
    resetTrialChecks: boolean,
  ) {
    setSavingId(user.id);
    setError("");
    try {
      const updated = await api.adminSetUserPlan(user.id, plan, resetTrialChecks);
      setUsers((prev) => prev.map((u) => (u.id === updated.id ? updated : u)));
      if (currentUser?.id === updated.id) {
        await refreshUser();
      }
      setMessage(`Тариф обновлён: ${updated.username} → ${planLabel(plan)}`);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Ошибка");
    } finally {
      setSavingId(null);
    }
  }

  return (
    <div className="page">
      <p>
        <Link to="/admin" className="muted">
          ← Обзор админки
        </Link>
      </p>
      <h1>Тарифы пользователей</h1>
      <p className="muted">
        Пробный — 5 проверок. Базовый и Про — без ограничений по числу проверок.
      </p>
      {message && <p className="success">{message}</p>}
      {error && <p className="error">{error}</p>}
      <div className="card-list">
        {users.map((user) => {
          const sub = user.subscription;
          const currentPlan = (sub?.plan ?? "trial") as SubscriptionPlan;
          const limited = isLimitedPlan(sub);
          return (
            <article key={user.id} className="card user-roles-card">
              <h3>
                {user.username}{" "}
                <span className="muted">({user.email})</span>
              </h3>
              <div className="role-admin-row">
                <span className="muted">Роли:</span>
                {user.roles.length > 0 ? (
                  user.roles.map((role) => (
                    <span key={role.id} className="role-chip">
                      {role.name}
                      <button
                        type="button"
                        className="btn btn-ghost btn-xs"
                        disabled={savingId === user.id}
                        onClick={() => removeRole(user, role.id)}
                        aria-label={`Убрать роль ${role.name}`}
                      >
                        ×
                      </button>
                    </span>
                  ))
                ) : (
                  <span className="muted">—</span>
                )}
                <select
                  value={roleSelection[user.id] ?? ""}
                  disabled={savingId === user.id}
                  onChange={(e) =>
                    setRoleSelection((prev) => ({ ...prev, [user.id]: e.target.value }))
                  }
                >
                  <option value="">Добавить роль…</option>
                  {roles
                    .filter((role) => !user.roles.some((r) => r.id === role.id))
                    .map((role) => (
                      <option key={role.id} value={role.id}>
                        {role.name}
                      </option>
                    ))}
                </select>
                <button
                  type="button"
                  className="btn btn-ghost"
                  disabled={savingId === user.id || !roleSelection[user.id]}
                  onClick={() => addRole(user, roleSelection[user.id])}
                >
                  Добавить
                </button>
              </div>
              {sub && (
                <p className="muted">
                  Сейчас: <strong>{planLabel(sub.plan)}</strong>
                  {limited ? (
                    <>
                      {" "}
                      — использовано {sub.trial_checks_used} из{" "}
                      {sub.trial_checks_limit ?? 5}, осталось {sub.trial_remaining ?? 0}
                    </>
                  ) : (
                    <> — проверки без ограничений</>
                  )}
                </p>
              )}
              <div className="plan-admin-row">
                <label>
                  Тариф
                  <select
                    value={currentPlan}
                    disabled={savingId === user.id}
                    onChange={(e) =>
                      changePlan(
                        user,
                        e.target.value as SubscriptionPlan,
                        false,
                      )
                    }
                  >
                    {ADMIN_PLAN_OPTIONS.map((opt) => (
                      <option key={opt.value} value={opt.value}>
                        {opt.label}
                      </option>
                    ))}
                  </select>
                </label>
                {limited && (
                  <button
                    type="button"
                    className="btn btn-ghost"
                    disabled={savingId === user.id}
                    onClick={() => changePlan(user, "trial", true)}
                  >
                    Сбросить 5 проверок
                  </button>
                )}
              </div>
            </article>
          );
        })}
      </div>
    </div>
  );
}
