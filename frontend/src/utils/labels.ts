import type { FragmentClass } from "../types";

export const FRAGMENT_CLASS_LABELS: Record<FragmentClass, string> = {
  bad: "Существенные недостатки",
  unfinished: "Не закончено",
  needs_explanation: "Требует пояснения",
};

export function fragmentClassLabel(value: string | null | undefined): string | null {
  if (!value) return null;
  return FRAGMENT_CLASS_LABELS[value as FragmentClass] ?? value;
}

const CONTENT_TYPE_LABELS: Record<string, string> = {
  text: "Текст",
  file: "Файл",
  image: "Изображение",
  photo: "Фото",
};

export function contentTypeLabel(value: string | null | undefined): string {
  if (!value) return "—";
  return CONTENT_TYPE_LABELS[value] ?? value;
}
