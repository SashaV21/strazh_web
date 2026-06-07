import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from "react";
import { api, clearTokens, setTokens, userHasPermission, userHasRole } from "../api/client";
import type { SubscriptionPlan, User } from "../types";

interface AuthContextValue {
  user: User | null;
  loading: boolean;
  login: (username: string, password: string) => Promise<void>;
  register: (
    username: string,
    email: string,
    password: string,
    passwordConfirm: string,
  ) => Promise<void>;
  logout: () => Promise<void>;
  refreshUser: () => Promise<void>;
  isEmailVerified: boolean;
  isLawyer: boolean;
  isAdmin: boolean;
  isTrial: boolean;
  isOnTrialPlan: boolean;
  trialRemaining: number | null;
  subscriptionPlan: string;
  canReview: boolean;
  hasPermission: (p: string) => boolean;
  selectPlan: (plan: SubscriptionPlan) => Promise<void>;
}

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  const refreshUser = useCallback(async () => {
    try {
      const me = await api.me();
      setUser(me);
    } catch {
      clearTokens();
      setUser(null);
    }
  }, []);

  useEffect(() => {
    const token = localStorage.getItem("access_token");
    if (!token) {
      setLoading(false);
      return;
    }
    refreshUser().finally(() => setLoading(false));
  }, [refreshUser]);

  const login = useCallback(
    async (username: string, password: string) => {
      const tokens = await api.login(username, password);
      setTokens(tokens);
      await refreshUser();
    },
    [refreshUser],
  );

  const register = useCallback(
    async (
      username: string,
      email: string,
      password: string,
      passwordConfirm: string,
    ) => {
      await api.register(username, email, password, passwordConfirm);
      await login(username, password);
    },
    [login],
  );

  const logout = useCallback(async () => {
    try {
      await api.logout();
    } catch {
      /* ignore */
    }
    clearTokens();
    setUser(null);
  }, []);

  const selectPlan = useCallback(
    async (plan: SubscriptionPlan) => {
      await api.selectPlan(plan);
      await refreshUser();
    },
    [refreshUser],
  );

  const hasPermission = useCallback(
    (p: string) => userHasPermission(user, p),
    [user],
  );

  const value = useMemo(() => {
    const plan = user?.subscription?.plan ?? "trial";
    const isOnTrialPlan =
      plan === "trial" && user?.subscription?.unlimited_checks !== true;
    const isAdmin =
      userHasRole(user, "admin") || userHasPermission(user, "content:manage");
    const isLawyer =
      isAdmin ||
      userHasRole(user, "lawyer") ||
      userHasRole(user, "expert") ||
      userHasPermission(user, "review:list") ||
      userHasPermission(user, "kb:read");
    const trialRemaining = isOnTrialPlan
      ? (user?.trial_remaining ?? user?.subscription?.trial_remaining ?? null)
      : null;
    return {
      user,
      loading,
      login,
      register,
      logout,
      refreshUser,
      selectPlan,
      hasPermission,
      isEmailVerified: Boolean(user?.email_verified),
      isLawyer,
      isAdmin,
      subscriptionPlan: plan,
      isOnTrialPlan,
      isTrial: isOnTrialPlan,
      trialRemaining,
      canReview:
        userHasPermission(user, "submission:review") || isAdmin,
    };
  }, [user, loading, login, register, logout, refreshUser, selectPlan, hasPermission]);

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within AuthProvider");
  return ctx;
}
