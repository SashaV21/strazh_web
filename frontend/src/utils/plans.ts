import type { SubscriptionPlan } from "../types";

export const PLAN_LABELS: Record<SubscriptionPlan | string, string> = {
  trial: "Пробный",
  basic: "Базовый",
  pro: "Про",
};

export const PLAN_DESCRIPTIONS: Record<SubscriptionPlan, string> = {
  trial: "5 проверок, краткий отчёт",
  basic: "Безлимитные проверки, расширенный отчёт",
  pro: "Безлимитные проверки, все разделы для юриста",
};

export const ADMIN_PLAN_OPTIONS: { value: SubscriptionPlan; label: string }[] = [
  { value: "trial", label: "Пробный — 5 проверок" },
  { value: "basic", label: "Базовый — безлимит" },
  { value: "pro", label: "Про — безлимит" },
];

export function planLabel(plan: string): string {
  return PLAN_LABELS[plan] ?? plan;
}

export function isLimitedPlan(sub?: {
  plan?: string;
  unlimited_checks?: boolean;
} | null): boolean {
  if (!sub) return true;
  if (sub.unlimited_checks === true) return false;
  if (sub.unlimited_checks === false) return true;
  return sub.plan === "trial";
}
