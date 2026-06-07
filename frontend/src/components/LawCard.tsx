import type { LawItem } from "../types";

export function LawCard({ law }: { law: LawItem }) {
  return (
    <article className="card law-card">
      <span className="law-category-tag">{law.category}</span>
      <h3>{law.title}</h3>
      <a href={law.url} target="_blank" rel="noreferrer" className="btn btn-ghost">
        Открыть на КонсультантПлюс ↗
      </a>
    </article>
  );
}
