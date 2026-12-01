function extractScore(text, marker) {
  const match = String(text || "").match(new RegExp(`\\[${marker}:\\s*(\\d{1,3})/100\\]`, "i"));
  return match ? Math.min(100, Number(match[1])) : null;
}

function SkillList({ title, skills, tone }) {
  if (!Array.isArray(skills) || skills.length === 0) return null;
  return (
    <div className="skill-group">
      <h4>{title}</h4>
      <div className="skill-tags">{skills.map((skill, index) => {
        const name = typeof skill === "string" ? skill : skill.skill || skill.name || JSON.stringify(skill);
        return <span className={`skill-tag ${tone}`} key={`${name}-${index}`}>{name}</span>;
      })}</div>
    </div>
  );
}

export default function Results({ result }) {
  const report = result.optimized_resume || "";
  const assessment = result.skill_assessment || {};
  const initialScore = extractScore(report, "INITIAL_SCORE");
  const potentialScore = extractScore(report, "POTENTIAL_SCORE");

  return (
    <div className="results-layout">
      <div className="result-card glass-card">
        <div className="result-card-title"><div><span className="step-label">SKILL ASSESSMENT</span><h3>What the AI found</h3></div><span className="result-sparkle">✦</span></div>
        {assessment.overall_summary && <p className="assessment-summary">{assessment.overall_summary}</p>}
        <div className="score-grid">
          {initialScore !== null && <div className="score-box"><span>Current score</span><strong>{initialScore}<small>/100</small></strong></div>}
          {potentialScore !== null && <div className="score-box score-box-highlight"><span>Potential score</span><strong>{potentialScore}<small>/100</small></strong></div>}
        </div>
        <SkillList title="Demonstrated skills" skills={assessment.demonstrated_skills} tone="skill-good" />
        <SkillList title="Mentioned but not demonstrated" skills={assessment.mentioned_only_skills} tone="skill-neutral" />
        <SkillList title="Skills to develop" skills={assessment.missing_skills} tone="skill-gap" />
        {Array.isArray(assessment.skill_details) && assessment.skill_details.length > 0 && (
          <div className="evidence-list"><h4>Skill evidence</h4>{assessment.skill_details.map((item, index) => <div className="evidence-row" key={index}><strong>{item.skill || item.name || "Skill"}</strong><span>{item.evidence || item.explanation || item.level || "See assessment"}</span></div>)}</div>
        )}
      </div>
      <div className="result-card glass-card report-card">
        <div className="result-card-title"><div><span className="step-label">OPTIMIZED CONTENT</span><h3>Your resume recommendations</h3></div><button className="copy-button" onClick={() => navigator.clipboard?.writeText(report)} type="button">Copy text</button></div>
        <pre className="report-text">{report || "The AI did not return an optimization report."}</pre>
      </div>
    </div>
  );
}
