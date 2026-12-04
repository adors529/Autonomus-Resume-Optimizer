
import { useState } from "react";
import "./Login.css";
import { authRequest } from "../../api";

export default function Login({ onLogin, onSignup }) {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");

  async function handleSubmit(event) {
  event.preventDefault();
  setError("");

  if (!email || !password) {
    setError("Please enter your email and password.");
    return;
  }

  try {
    await authRequest("login", email, password); // calls backend, saves token
    onLogin({ email }); // tell the parent that login succeeded
  } catch (err) {
    setError(err.message); // e.g. "Invalid email or password"
  }
}

  return (
    <div className="login-page">
      <div className="signup-glow blue" />
      <div className="signup-glow mint" />

      <nav className="signup-nav">
        <div className="signup-logo">
          <b>R</b> Resume<span>IQ</span>
        </div>
        <span className="back-link">Welcome Back</span>
      </nav>

      <main className="login-layout">
        <section className="login-copy">
          <div className="signup-kicker">
            <i /> YOUR NEXT OPPORTUNITY STARTS HERE
          </div>

          <h1>
            Welcome back.
            <br />
            <em>Your journey continues.</em>
          </h1>

          <p>
            Sign in to access your resume insights, improve your profile,
            and prepare for your next career opportunity.
          </p>

          <div className="signup-benefit">
            <b>✓</b>
            <div>
              <strong>Your Resume Insights</strong>
              <small>Continue improving your resume.</small>
            </div>
          </div>

          <div className="signup-benefit">
            <b>✓</b>
            <div>
              <strong>Your Career Goals</strong>
              <small>Stay focused on your target role.</small>
            </div>
          </div>

          <div className="signup-benefit">
            <b>✓</b>
            <div>
              <strong>Your Next Opportunity</strong>
              <small>Take the next step with confidence.</small>
            </div>
          </div>
        </section>

        <section className="login-panel">
          <div className="panel-heading">
            <small>WELCOME BACK</small>
            <h2>Login to ResumeIQ</h2>
            <p>Enter your account details below.</p>
          </div>

          <form className="login-form" onSubmit={handleSubmit}>
            <label htmlFor="login-email">Email Address</label>
            <input
              id="login-email"
              type="email"
              placeholder="Enter your email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
            />

            <label htmlFor="login-password">Password</label>
            <input
              id="login-password"
              type="password"
              placeholder="Enter your password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
            />

            {error && (
              <div className="signup-error" role="alert">
                {error}
              </div>
            )}

            <button className="signup-submit" type="submit">
              Login <span>↗</span>
            </button>
          </form>

          <div className="login-prompt">
            Don't have an account?{" "}
            <button type="button" onClick={onSignup}>
              Create Account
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
