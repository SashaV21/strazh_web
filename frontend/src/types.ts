export type AnalysisStatus = "pending" | "processing" | "done" | "failed";

export type AnalysisResult = "legal" | "illegal" | "consultation" | "unknown";

export type FragmentClass = "bad" | "unfinished" | "needs_explanation";

export type ReportTier = "brief" | "extended";

export type SubscriptionPlan = "trial" | "basic" | "pro";

export interface LawReference {
  title: string;
  url: string | null;
}

export interface StructuredAnalysis {
  result: AnalysisResult;
  comment: string;
  laws: LawReference[];
  raw_answer: string;
}

export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

export interface Role {
  id: string;
  name: string;
  description: string | null;
  permissions: { inner_name: string }[];
}

export interface SubscriptionInfo {
  plan: string;
  unlimited_checks?: boolean;
  trial_checks_used: number;
  trial_checks_limit: number | null;
  trial_remaining: number | null;
}

export interface User {
  id: string;
  username: string;
  email: string;
  is_active: boolean;
  created_at: string;
  roles: Role[];
  email_verified?: boolean;
  subscription?: SubscriptionInfo | null;
  trial_remaining?: number | null;
  permissions?: string[];
  statistics_summary?: StatisticsSummary | null;
}

export interface AdminUser extends User {
  subscription: SubscriptionInfo | null;
}

export interface Submission {
  id: string;
  user_id: string;
  content_type: string;
  raw_content: string | null;
  analysis_status: AnalysisStatus;
  suspicious: boolean;
  reviewed_by_expert: boolean;
  ai_response: string | null;
  final_response: string | null;
  ai_confidence: number | null;
  ai_result: AnalysisResult | null;
  ai_comment: string | null;
  ai_laws: LawReference[] | null;
  structured_analysis: StructuredAnalysis | null;
  fragment_class: FragmentClass | null;
  task_name: string | null;
  fragment_description: string | null;
  grammar_ok: boolean | null;
  grammar_issues: string[] | null;
  report_tier: ReportTier | null;
  created_at: string;
  updated_at: string | null;
}

export interface Paginated<T> {
  items: T[];
  total: number;
  limit: number;
  offset: number;
}

export interface LawItem {
  id: string;
  title: string;
  url: string;
  category: string;
  is_custom?: boolean;
}

export interface LawCategory {
  name: string;
  laws: LawItem[];
}

export interface LawsCatalog {
  categories: LawCategory[];
  total: number;
}

export interface PracticeItem {
  id: string;
  title: string;
  category: string;
  summary: string;
  url: string | null;
}

export interface BlogPost {
  id: string;
  title: string;
  slug: string;
  body: string;
  published: boolean;
  created_at: string;
}

export interface StatisticsSummary {
  total_checks: number;
  by_fragment_class: Record<string, number>;
  by_ai_result: Record<string, number>;
  pending_review: number;
}

export interface GeneratedReport {
  id: string;
  title: string;
  body: string;
  data: Record<string, unknown> | null;
  created_at: string;
}

export interface ApiError {
  code?: string;
  message?: string;
  detail?: string;
}
