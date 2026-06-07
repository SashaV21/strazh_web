import { Link } from "react-router-dom";
import type { Submission } from "../types";
import { contentTypeLabel, fragmentClassLabel } from "../utils/labels";
import { StatusBadge } from "./StatusBadge";
import { VerdictBadge } from "./VerdictBadge";

function preview(text: string | null, max = 120): string {
  if (!text) return "—";
  return text.length > max ? `${text.slice(0, max)}…` : text;
}

function formatDate(iso: string): string {
  return new Date(iso).toLocaleString("ru-RU");
}

export function SubmissionCard({ submission }: { submission: Submission }) {
  return (
    <Link to={`/assistant/checks/${submission.id}`} className="card submission-card">
      <div className="card-top">
        <StatusBadge status={submission.analysis_status} />
        {fragmentClassLabel(submission.fragment_class) && (
          <span className="badge">
            {fragmentClassLabel(submission.fragment_class)}
          </span>
        )}
        {submission.ai_result && <VerdictBadge result={submission.ai_result} />}
        <span className="muted">{contentTypeLabel(submission.content_type)}</span>
        {submission.suspicious && !submission.reviewed_by_expert && (
          <span className="badge badge-warn">На проверку</span>
        )}
        {submission.reviewed_by_expert && (
          <span className="badge badge-ok">Эксперт</span>
        )}
      </div>
      <p className="card-text">{preview(submission.raw_content)}</p>
      <div className="card-meta muted">{formatDate(submission.created_at)}</div>
    </Link>
  );
}
