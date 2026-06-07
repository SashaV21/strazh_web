import type {
  ApiError,
  BlogPost,
  GeneratedReport,
  LawItem,
  LawsCatalog,
  Paginated,
  PracticeItem,
  AdminUser,
  Role,
  StatisticsSummary,
  Submission,
  SubscriptionPlan,
  TokenResponse,
  User,
} from "../types";

const API_BASE = "/api/strazh/v1";

function getAccessToken(): string | null {
  return localStorage.getItem("access_token");
}

function getRefreshToken(): string | null {
  return localStorage.getItem("refresh_token");
}

export function setTokens(tokens: TokenResponse): void {
  localStorage.setItem("access_token", tokens.access_token);
  localStorage.setItem("refresh_token", tokens.refresh_token);
}

export function clearTokens(): void {
  localStorage.removeItem("access_token");
  localStorage.removeItem("refresh_token");
}

async function parseError(response: Response): Promise<string> {
  try {
    const data = (await response.json()) as ApiError;
    return data.message || data.detail || `HTTP ${response.status}`;
  } catch {
    return `HTTP ${response.status}`;
  }
}

async function refreshAccessToken(): Promise<boolean> {
  const refreshToken = getRefreshToken();
  if (!refreshToken) return false;

  const response = await fetch(`${API_BASE}/auth/refresh`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ refresh_token: refreshToken }),
  });

  if (!response.ok) {
    clearTokens();
    return false;
  }

  const tokens = (await response.json()) as TokenResponse;
  setTokens(tokens);
  return true;
}

async function request<T>(
  path: string,
  options: RequestInit = {},
  retry = true,
): Promise<T> {
  const headers = new Headers(options.headers);
  const token = getAccessToken();
  if (token) headers.set("Authorization", `Bearer ${token}`);

  const response = await fetch(`${API_BASE}${path}`, { ...options, headers });

  if (response.status === 401 && retry) {
    const refreshed = await refreshAccessToken();
    if (refreshed) return request<T>(path, options, false);
  }

  if (!response.ok) {
    throw new Error(await parseError(response));
  }

  if (response.status === 204) return undefined as T;
  return (await response.json()) as T;
}

export const api = {
  login(username: string, password: string) {
    return request<TokenResponse>("/auth/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username, password }),
    });
  },

  register(
    username: string,
    email: string,
    password: string,
    passwordConfirm: string,
  ) {
    return request<User>("/auth/register", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        username,
        email,
        password,
        password_confirm: passwordConfirm,
      }),
    });
  },

  me() {
    return request<User>("/auth/me");
  },

  verifyEmail(token: string) {
    return request<{ status: string }>(`/auth/verify-email?token=${encodeURIComponent(token)}`);
  },

  verifyEmailCode(code: string) {
    return request<{ status: string }>("/auth/verify-email/code", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ code }),
    });
  },

  resendVerification() {
    return request<void>("/auth/resend-verification", { method: "POST" });
  },

  selectPlan(plan: SubscriptionPlan) {
    return request<{ plan: string }>("/subscription/select-plan", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ plan }),
    });
  },

  logout() {
    return request<void>("/auth/logout", { method: "POST" });
  },

  listSubmissions(limit = 20, offset = 0, status?: string) {
    const params = new URLSearchParams({
      limit: String(limit),
      offset: String(offset),
    });
    if (status) params.set("status", status);
    return request<Paginated<Submission>>(`/submissions?${params}`);
  },

  pendingCount() {
    return request<{ count: number }>("/submissions/pending-count");
  },

  getSubmission(id: string) {
    return request<Submission>(`/submissions/${id}`);
  },

  createSubmissionText(text: string) {
    const form = new FormData();
    form.append("text", text);
    return request<Submission>("/submissions", { method: "POST", body: form });
  },

  createSubmissionFile(file: File) {
    const form = new FormData();
    form.append("file", file);
    return request<Submission>("/submissions", { method: "POST", body: form });
  },

  retrySubmission(id: string) {
    return request<Submission>(`/submissions/${id}/retry`, { method: "POST" });
  },

  reviewQueue(limit = 20, offset = 0) {
    const params = new URLSearchParams({
      limit: String(limit),
      offset: String(offset),
    });
    return request<Paginated<Submission>>(`/review-queue?${params}`);
  },

  getReviewItem(id: string) {
    return request<Submission>(`/review-queue/${id}`);
  },

  reviewFromQueue(
    id: string,
    finalResponse: string,
    templateData?: Record<string, string>,
  ) {
    return request<Submission>(`/review-queue/${id}`, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        final_response: finalResponse,
        template_data: templateData,
      }),
    });
  },

  adminReviewQueue(limit = 20, offset = 0, result?: string) {
    const params = new URLSearchParams({
      limit: String(limit),
      offset: String(offset),
    });
    if (result) params.set("result", result);
    return request<Paginated<Submission>>(
      `/admin/submissions/review-queue?${params}`,
    );
  },

  adminReviewSubmission(id: string, finalResponse: string) {
    return request<Submission>(`/admin/submissions/${id}/review`, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ final_response: finalResponse }),
    });
  },

  listLaws(q?: string, category?: string) {
    const params = new URLSearchParams();
    if (q) params.set("q", q);
    if (category) params.set("category", category);
    const qs = params.toString();
    return request<LawsCatalog>(`/knowledge/laws${qs ? `?${qs}` : ""}`);
  },

  listPractice(q?: string, category?: string, limit = 50) {
    const params = new URLSearchParams({ limit: String(limit), offset: "0" });
    if (q) params.set("q", q);
    if (category) params.set("category", category);
    return request<Paginated<PracticeItem>>(`/knowledge/practice?${params}`);
  },

  knowledgeSearchHistory() {
    return request<string[]>("/knowledge/search-history");
  },

  listBlogPosts(q?: string) {
    const params = new URLSearchParams({ limit: "20", offset: "0" });
    if (q) params.set("q", q);
    return request<Paginated<BlogPost>>(`/blog/posts?${params}`);
  },

  getBlogPost(slug: string) {
    return request<BlogPost>(`/blog/posts/${slug}`);
  },

  blogSearchHistory() {
    return request<string[]>("/blog/search-history");
  },

  statisticsSummary() {
    return request<StatisticsSummary>("/statistics/summary");
  },

  createReport(title?: string) {
    return request<GeneratedReport>("/statistics/reports", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ title: title ?? "Отчёт по проверкам" }),
    });
  },

  listReports() {
    return request<GeneratedReport[]>("/statistics/reports");
  },

  exportReport(id: string) {
    return fetch(`${API_BASE}/statistics/reports/${id}/export`, {
      headers: { Authorization: `Bearer ${getAccessToken()}` },
    });
  },

  adminCreateBlogPost(data: {
    title: string;
    slug: string;
    body: string;
    published?: boolean;
  }) {
    return request<BlogPost>("/admin/blog/posts", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(data),
    });
  },

  adminCreateLaw(data: {
    title: string;
    url?: string;
    category?: string;
  }) {
    return request<LawItem>("/admin/knowledge/laws", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(data),
    });
  },

  adminListUsers(limit = 50, offset = 0) {
    const params = new URLSearchParams({
      limit: String(limit),
      offset: String(offset),
    });
    return request<Paginated<AdminUser>>(`/admin/users?${params}`);
  },

  adminSetUserPlan(
    userId: string,
    plan: SubscriptionPlan,
    resetTrialChecks = false,
  ) {
    return request<AdminUser>(`/admin/users/${userId}/plan`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ plan, reset_trial_checks: resetTrialChecks }),
    });
  },

  adminListRoles() {
    return request<Role[]>("/auth/roles");
  },

  adminSetUserRoles(userId: string, roleIds: string[]) {
    return request<User>(`/auth/users/${userId}/roles`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ role_ids: roleIds }),
    });
  },

  adminDeleteBlogPost(postId: string) {
    return request<void>(`/admin/blog/posts/${postId}`, { method: "DELETE" });
  },

  adminDeleteLaw(lawId: string) {
    return request<void>(`/admin/knowledge/laws/${encodeURIComponent(lawId)}`, {
      method: "DELETE",
    });
  },

  adminDeletePractice(itemId: string) {
    return request<void>(`/admin/knowledge/practice/${itemId}`, {
      method: "DELETE",
    });
  },

  adminCreatePractice(data: {
    title: string;
    category: string;
    summary: string;
    url?: string;
  }) {
    return request<PracticeItem>("/admin/knowledge/practice", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(data),
    });
  },
};

export function userHasPermission(user: User | null, permission: string): boolean {
  if (!user) return false;
  if (user.permissions?.includes(permission)) return true;
  return user.roles.some((role) =>
    role.permissions.some((p) => p.inner_name === permission),
  );
}

export function userHasRole(user: User | null, roleName: string): boolean {
  if (!user) return false;
  return user.roles.some((r) => r.name === roleName);
}
