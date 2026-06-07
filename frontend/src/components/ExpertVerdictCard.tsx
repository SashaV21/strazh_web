export function ExpertVerdictCard({ text }: { text: string }) {
  return (
    <div className="analysis-card expert-card">
      <div className="analysis-card-header">
        <span className="verdict-badge verdict-expert">Заключение эксперта</span>
      </div>
      <section className="analysis-section">
        <p>{text}</p>
      </section>
    </div>
  );
}
