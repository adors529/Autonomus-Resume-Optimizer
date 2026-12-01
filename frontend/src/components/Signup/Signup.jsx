import { useState } from "react";
import Header from "./components/Header";
import ResumeUpload from "./components/ResumeUpload";
import Results from "./components/Results";
import Signup from "./components/Signup";
import "./App.css";

const API_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

export default function App() {
  const [file, setFile] = useState(null);
  const [targetRole, setTargetRole] = useState("");
  const [jobDescription, setJobDescription] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState(null);
  const [showSignup, setShowSignup] = useState(true);

  async function handleOptimize(event) {
    event.preventDefault();
    setError("");
    setResult(null);

    if (!file) {
      setError("Please upload your resume first.");
      return;
    }
    if (!targetRole.trim()) {
      setError("Please enter the target job role.");
      return;
    }

    const formData = new FormData();
    formData.append("file", file);
    formData.append("target_role", targetRole.trim());
    formData.append("job_description", jobDescription.trim());

    setLoading(true);
    try {
      const response = await fetch(`${API_URL}/optimize`, {
        method: "POST",
        body: formData,
      });

      const data = await response.json().catch(() => ({}));
      if (!response.ok) {
        throw new Error(
          data.detail || data.message || "Resume analysis failed.",
        );
      }
      if (data.status === "error") {
        throw new Error(
          data.message || "The server could not process your resume.",
        );
      }
      setResult(data);
    } catch (err) {
      setError(
        err.message === "Failed to fetch"
          ? `Could not connect to the backend. Check that the FastAPI server is running at ${API_URL}.`
          : err.message,
      );
    } finally {
      setLoading(false);
    }
  }

  function resetForm() {
    setFile(null);
    setTargetRole("");
    setJobDescription("");
    setResult(null);
    setError("");
  }

  return (
    <>
      {showSignup ? (
        <Signup
          onBack={() => setShowSignup(false)}
          onSignup={(account) => {
            console.log("Signup details:", account);
          }}
        />
      ) : (
        <div className="app-shell">
          <div className="mesh mesh-blue" />
          <div className="mesh mesh-mint" />
          <Header />

          <main className="main-content">
            <section className="hero-section">
              <div className="eyebrow">
                <span className="eyebrow-dot" /> AI-POWERED CAREER TOOL
              </div>
              <h1>
                Make your next move
                <br />
                <span>your best move.</span>
              </h1>
              <p className="hero-copy">
                Get your resume ready for the role you want. Understand your
                skill gaps, improve your experience, and present your strengths
                with confidence.
              </p>
            </section>

            <section className="workspace-grid">
              <form
                className="optimizer-form glass-card"
                onSubmit={handleOptimize}
              >
                <div className="section-heading">
                  <div>
                    <span className="step-label">01 / YOUR PROFILE</span>
                    <h2>Start with your resume</h2>
                    <p>Share your resume and the role you're aiming for.</p>
                  </div>
                  <div className="heading-icon">✦</div>
                </div>

                <ResumeUpload file={file} onFileChange={setFile} />

                <div className="form-group">
                  <label htmlFor="targetRole">Target job role</label>
                  <input
                    id="targetRole"
                    value={targetRole}
                    onChange={(e) => setTargetRole(e.target.value)}
                    placeholder="e.g. Business Analyst"
                    maxLength={120}
                  />
                </div>

                <div className="form-group">
                  <label htmlFor="jobDescription">
                    Job description{" "}
                    <span className="optional">(optional, recommended)</span>
                  </label>
                  <textarea
                    id="jobDescription"
                    value={jobDescription}
                    onChange={(e) => setJobDescription(e.target.value)}
                    placeholder="Paste the job description here so the AI can assess your resume against the role..."
                    rows={5}
                  />
                </div>

                {error && (
                  <div className="error-message" role="alert">
                    {error}
                  </div>
                )}

                <button
                  className="analyze-button"
                  type="submit"
                  disabled={loading}
                >
                  {loading ? (
                    <>
                      <span className="spinner" /> Analyzing your resume...
                    </>
                  ) : (
                    <>
                      Analyze my resume <span>↗</span>
                    </>
                  )}
                </button>
                <p className="privacy-note">
                  <span>◈</span> Your resume is processed for this analysis.
                  Avoid uploading sensitive personal information.
                </p>
              </form>

              <aside className="side-panel">
                <div className="preview-card glass-card">
                  <div className="preview-topline">
                    <span className="preview-label">YOUR CAREER, REFRAMED</span>
                    <span className="live-pill">
                      <i /> AI READY
                    </span>
                  </div>
                  <div className="score-visual">
                    <div className="score-ring">
                      <div>
                        <strong>94</strong>
                        <small>/100</small>
                      </div>
                    </div>
                    <div className="score-caption">
                      <strong>Potential match</strong>
                      <span>Example score preview</span>
                    </div>
                  </div>
                  <div className="preview-divider" />
                  <div className="preview-point">
                    <span className="point-check">✓</span>
                    <div>
                      <strong>Highlight relevant skills</strong>
                      <small>Bring important experience forward</small>
                    </div>
                  </div>
                  <div className="preview-point">
                    <span className="point-check">✓</span>
                    <div>
                      <strong>Find skill gaps</strong>
                      <small>See what the target role requires</small>
                    </div>
                  </div>
                  <div className="preview-point">
                    <span className="point-check">✓</span>
                    <div>
                      <strong>Strengthen your story</strong>
                      <small>Make your achievements clearer</small>
                    </div>
                  </div>
                </div>
                <div className="tip-card">
                  <span className="tip-icon">✧</span>
                  <div>
                    <strong>A better match starts with context.</strong>
                    <p>
                      Add the job description to get a more relevant assessment.
                    </p>
                  </div>
                </div>
              </aside>
            </section>

            {result && (
              <section className="results-section" id="results">
                <div className="results-heading">
                  <div>
                    <span className="step-label">02 / YOUR RESULTS</span>
                    <h2>Your resume analysis</h2>
                  </div>
                  <button
                    className="text-button"
                    type="button"
                    onClick={resetForm}
                  >
                    Start new analysis ↗
                  </button>
                </div>
                <Results result={result} />
              </section>
            )}

            <section className="roles-section">
              <div className="roles-heading">
                <div>
                  <span className="step-label">EXPLORE YOUR NEXT STEP</span>
                  <h2>Popular career paths</h2>
                </div>
                <p>Use a target role to focus your resume analysis.</p>
              </div>
              <div className="roles-grid">
                {[
                  [
                    "◫",
                    "Business Analyst",
                    "Turn business needs into clear solutions",
                    "Analytics",
                  ],
                  [
                    "⌘",
                    "Frontend Developer",
                    "Build thoughtful digital experiences",
                    "Technology",
                  ],
                  [
                    "◎",
                    "Data Analyst",
                    "Find insights in data and trends",
                    "Analytics",
                  ],
                  [
                    "✳",
                    "Implementation Analyst",
                    "Help teams adopt useful software",
                    "Technology",
                  ],
                ].map(([icon, title, desc, category]) => (
                  <button
                    className="role-card"
                    type="button"
                    key={title}
                    onClick={() => {
                      setTargetRole(title);
                      window.scrollTo({ top: 0, behavior: "smooth" });
                    }}
                  >
                    <span className="role-icon">{icon}</span>
                    <span className="role-category">{category}</span>
                    <strong>{title}</strong>
                    <small>{desc}</small>
                    <span className="role-arrow">↗</span>
                  </button>
                ))}
              </div>
            </section>
          </main>
          <footer className="footer">
            <span>ResumeIQ</span>
            <span>Designed to help people show their potential.</span>
          </footer>
        </div>
      )}
    </>
  );
}
