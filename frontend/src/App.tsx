import { Navigate, Route, Routes } from "react-router-dom";

import { AuthProvider, useAuth } from "./auth/AuthContext";
import { AdminLayout } from "./components/AdminLayout";
import { LawyerLayout } from "./components/LawyerLayout";
import { PublicLayout } from "./components/PublicLayout";
import { AdminBlogPage } from "./pages/admin/AdminBlogPage";
import { AdminHubPage } from "./pages/admin/AdminHubPage";
import { AdminKnowledgePage } from "./pages/admin/AdminKnowledgePage";
import { AdminUsersPage } from "./pages/admin/AdminUsersPage";
import { AdminReviewPage } from "./pages/AdminReviewPage";
import { AssistantCheckPage } from "./pages/AssistantCheckPage";
import { AssistantHistoryPage } from "./pages/AssistantHistoryPage";
import { AssistantPage } from "./pages/AssistantPage";
import { BlogPage } from "./pages/BlogPage";
import { BlogPostPage } from "./pages/BlogPostPage";
import { KnowledgePage } from "./pages/KnowledgePage";
import { LandingPage } from "./pages/LandingPage";
import { LoginPage } from "./pages/LoginPage";
import { RegisterPage } from "./pages/RegisterPage";
import { ReviewDetailPage, ReviewListPage } from "./pages/ReviewListPage";
import { AccountPage } from "./pages/AccountPage";
import { StatisticsPage } from "./pages/StatisticsPage";
import { SubscriptionPage } from "./pages/SubscriptionPage";
import { VerifyEmailPage } from "./pages/VerifyEmailPage";

function ProtectedRoute({ children }: { children: React.ReactNode }) {
  const { user, loading } = useAuth();
  if (loading) return <div className="loading-screen">Загрузка…</div>;
  if (!user) return <Navigate to="/login" replace />;
  return <>{children}</>;
}

function VerifiedRoute({ children }: { children: React.ReactNode }) {
  const { user, loading, isEmailVerified } = useAuth();
  if (loading) return <div className="loading-screen">Загрузка…</div>;
  if (!user) return <Navigate to="/login" replace />;
  if (!isEmailVerified) return <Navigate to="/verify-email" replace />;
  return <>{children}</>;
}

function PermissionRoute({
  permission,
  children,
}: {
  permission: string;
  children: React.ReactNode;
}) {
  const { hasPermission, isAdmin, loading, user } = useAuth();
  if (loading) return <div className="loading-screen">Загрузка…</div>;
  if (!user) return <Navigate to="/login" replace />;
  if (!hasPermission(permission) && !isAdmin) {
    return <Navigate to="/assistant" replace />;
  }
  return <>{children}</>;
}

function AdminRoute({ children }: { children: React.ReactNode }) {
  const { isAdmin, loading, user } = useAuth();
  if (loading) return <div className="loading-screen">Загрузка…</div>;
  if (!user) return <Navigate to="/login" replace />;
  if (!isAdmin) return <Navigate to="/assistant" replace />;
  return <>{children}</>;
}

function LegacyRedirect({ to }: { to: string }) {
  return <Navigate to={to} replace />;
}

export default function App() {
  return (
    <AuthProvider>
      <Routes>
        <Route element={<PublicLayout />}>
          <Route index element={<LandingPage />} />
          <Route path="login" element={<LoginPage />} />
          <Route path="register" element={<RegisterPage />} />
        </Route>

        <Route
          path="verify-email"
          element={
            <ProtectedRoute>
              <VerifyEmailPage />
            </ProtectedRoute>
          }
        />
        <Route
          path="subscription"
          element={
            <ProtectedRoute>
              <SubscriptionPage />
            </ProtectedRoute>
          }
        />

        <Route
          element={
            <VerifiedRoute>
              <LawyerLayout />
            </VerifiedRoute>
          }
        >
          <Route path="assistant" element={<AssistantPage />} />
          <Route path="assistant/checks/:id" element={<AssistantCheckPage />} />
          <Route path="assistant/history" element={<AssistantHistoryPage />} />
          <Route path="account" element={<AccountPage />} />
          <Route
            path="blog"
            element={
              <PermissionRoute permission="blog:read">
                <BlogPage />
              </PermissionRoute>
            }
          />
          <Route
            path="blog/:slug"
            element={
              <PermissionRoute permission="blog:read">
                <BlogPostPage />
              </PermissionRoute>
            }
          />
          <Route
            path="review-list"
            element={
              <PermissionRoute permission="review:list">
                <ReviewListPage />
              </PermissionRoute>
            }
          />
          <Route
            path="review-list/:id"
            element={
              <PermissionRoute permission="review:list">
                <ReviewDetailPage />
              </PermissionRoute>
            }
          />
          <Route
            path="knowledge"
            element={
              <PermissionRoute permission="kb:read">
                <KnowledgePage />
              </PermissionRoute>
            }
          />
          <Route
            path="statistics"
            element={
              <PermissionRoute permission="stats:read">
                <StatisticsPage />
              </PermissionRoute>
            }
          />
        </Route>

        <Route
          element={
            <VerifiedRoute>
              <AdminRoute>
                <AdminLayout />
              </AdminRoute>
            </VerifiedRoute>
          }
        >
          <Route path="admin" element={<AdminHubPage />} />
          <Route path="admin/blog" element={<AdminBlogPage />} />
          <Route path="admin/knowledge" element={<AdminKnowledgePage />} />
          <Route path="admin/users" element={<AdminUsersPage />} />
          <Route path="admin/review" element={<AdminReviewPage />} />
        </Route>

        <Route path="check" element={<LegacyRedirect to="/assistant" />} />
        <Route path="submissions" element={<LegacyRedirect to="/assistant/history" />} />
        <Route path="submissions/:id" element={<LegacyRedirect to="/assistant" />} />
        <Route path="pending" element={<LegacyRedirect to="/review-list" />} />
        <Route path="about" element={<LegacyRedirect to="/" />} />

        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </AuthProvider>
  );
}
