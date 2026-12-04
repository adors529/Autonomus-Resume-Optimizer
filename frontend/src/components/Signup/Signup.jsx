import { useState } from "react";
import "./Signup.css";
import { authRequest } from "../../api";

export default function Signup({ onLogin, onSignup }) {
  const [role, setRole] = useState("candidate");
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [error, setError] = useState("");

  async function handleSubmit(event) {
  event.preventDefault();
  setError("");

  if (password.length < 8) {
    setError("Password must contain at least 8 characters.");
    return;
  }

  if (password !== confirmPassword) {
    setError("Passwords do not match.");
    return;
  }

  try {
    await authRequest("signup", email, password); // backend saves the user and returns a token
    onSignup({ name, email, role }); // only runs if signup succeeded
  } catch (err) {
    setError(err.message); // e.g. "Email already registered"
  }
}

  return (
    <div className="signup-page">
      <div className="signup-glow blue" />
      <div className="signup-glow mint" />

      <nav className="signup-nav">
        <button className="signup-logo" type="button" onClick={onLogin}>
          <b>R</b> Resume<span>IQ</span>
        </button>

        <button className="back-link" type="button" onClick={onLogin}>
          ← Back to Login
        </button>
      </nav>

      <main className="signup-layout">
        <section className="signup-copy">
          <div className="signup-kicker">
            <i /> YOUR CAREER JOURNEY STARTS HERE
          </div>

          <h1>
            Build your future.
            <br />
            <em>Start today.</em>
          </h1>

          <p>
            Create your ResumeIQ account and take the next step towards better
            career opportunities with AI-powered resume insights.
          </p>

          <div className="signup-benefit">
            <b>✓</b>
            <div>
              <strong>Smart Resume Analysis</strong>
              <small>Understand your resume strengths.</small>
            </div>
          </div>

          <div className="signup-benefit">
            <b>✓</b>
            <div>
              <strong>Identify Skill Gaps</strong>
              <small>Discover what your target role requires.</small>
            </div>
          </div>

          <div className="signup-benefit">
            <b>✓</b>
            <div>
              <strong>Improve Your Profile</strong>
              <small>Present your experience with confidence.</small>
            </div>
          </div>

          <blockquote>
            Your next opportunity begins with presenting your potential.
          </blockquote>
        </section>

        <section className="signup-panel">
          <div className="panel-heading">
            <small>CREATE YOUR ACCOUNT</small>
            <h2>Join ResumeIQ</h2>
            <p>Enter your details to get started.</p>
          </div>

          <div className="role-switch">
            <button
              type="button"
              className={role === "candidate" ? "chosen" : ""}
              onClick={() => setRole("candidate")}
            >
              <i className="role-symbol candidate-symbol">♙</i>
              <span>
                <strong>Candidate</strong>
                <small>Find opportunities</small>
              </span>
              <i />
            </button>

            <button
              type="button"
              className={role === "recruiter" ? "chosen" : ""}
              onClick={() => setRole("recruiter")}
            >
              <i className="role-symbol recruiter-symbol">♧</i>
              <span>
                <strong>Recruiter</strong>
                <small>Find talent</small>
              </span>
              <i />
            </button>
          </div>

          <form className="signup-form" onSubmit={handleSubmit}>
            <label htmlFor="signup-name">Full Name</label>
            <input
              id="signup-name"
              type="text"
              placeholder="Enter your full name"
              value={name}
              onChange={(e) => setName(e.target.value)}
              required
            />

            <label htmlFor="signup-email">Email Address</label>
            <input
              id="signup-email"
              type="email"
              placeholder="Enter your email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
            />

            <label htmlFor="signup-password">Password</label>
            <input
              id="signup-password"
              type="password"
              placeholder="Create a password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              minLength={8}
              required
            />

            <label htmlFor="signup-confirm">Confirm Password</label>
            <input
              id="signup-confirm"
              type="password"
              placeholder="Re-enter your password"
              value={confirmPassword}
              onChange={(e) => setConfirmPassword(e.target.value)}
              required
            />

            {role === "candidate" && (
              <div className="candidate-hint">
                ✦ Your account will help you analyze resumes and prepare for
                your target job roles.
              </div>
            )}

            {role === "recruiter" && (
              <div className="candidate-hint">
                ✦ Recruiter accounts can be used for recruitment-related
                features.
              </div>
            )}

            {error && (
              <div className="signup-error" role="alert">
                {error}
              </div>
            )}

            <button className="signup-submit" type="submit">
              Create Account <span>↗</span>
            </button>

            <p className="signup-terms">
              By creating an account, you agree to our Terms of Service and
              Privacy Policy.
            </p>
          </form>

          <div className="login-prompt">
            Already have an account?{" "}
            <button type="button" onClick={onLogin}>
              Login
            </button>
          </div>
        </section>
      </main>

      <footer className="signup-footer">
        <span>© 2026 ResumeIQ</span>
        <span>Designed to help people show their potential.</span>
      </footer>
    </div>
  );
}
