import { useAuth } from "../auth/AuthContext";
import { AppLayout } from "./AppLayout";
import { PublicLayout } from "./PublicLayout";

export function SharedPageLayout() {
  const { user, loading } = useAuth();

  if (loading) {
    return <div className="loading-screen">Загрузка…</div>;
  }

  if (user) {
    return <AppLayout />;
  }

  return <PublicLayout />;
}
