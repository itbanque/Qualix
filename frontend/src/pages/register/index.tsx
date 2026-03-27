import { FormEvent, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { getGoogleLoginUrl, registerWithEmail } from "../../services/auth-service";

export function RegisterPage() {
  const navigate = useNavigate();
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setSubmitting(true);
    setError(null);

    try {
      await registerWithEmail({ fullName, email, password });
      navigate("/login", { replace: true });
    } catch (submitError) {
      setError(submitError instanceof Error ? submitError.message : "Unable to create account.");
      setSubmitting(false);
    }
  }

  return (
    <main className="login-page">
      <section className="auth-page__panel">
        <div className="auth-page__card">
          <div className="auth-page__brand">Qualix</div>

          <div className="auth-page__header">
            <h1>Create account</h1>
            <p>Create your account to get started.</p>
          </div>

          <form className="auth-page__form" onSubmit={handleSubmit}>
            <label>
              <span>Full name</span>
              <input
                autoComplete="name"
                name="fullName"
                onChange={(event) => setFullName(event.target.value)}
                placeholder="Enter your name"
                required
                type="text"
                value={fullName}
              />
            </label>

            <label>
              <span>Email</span>
              <input
                autoComplete="email"
                name="email"
                onChange={(event) => setEmail(event.target.value)}
                placeholder="Enter your email"
                required
                type="email"
                value={email}
              />
            </label>

            <label>
              <span>Password</span>
              <input
                autoComplete="new-password"
                name="password"
                onChange={(event) => setPassword(event.target.value)}
                placeholder="Create a password"
                required
                type="password"
                value={password}
              />
            </label>

            {error ? <div className="auth-page__error">{error}</div> : null}

            <button className="auth-page__submit" disabled={submitting} type="submit">
              {submitting ? "Creating account..." : "Create account"}
            </button>
          </form>

          <a className="auth-page__oauth" href={getGoogleLoginUrl()}>
            <span className="auth-page__oauth-icon" aria-hidden="true">
              <svg viewBox="0 0 24 24" focusable="false">
                <path
                  d="M21.805 12.23c0-.78-.069-1.53-.198-2.25H12v4.261h5.488a4.69 4.69 0 0 1-2.036 3.079v2.56h3.294c1.929-1.777 3.059-4.398 3.059-7.65Z"
                  fill="#4285F4"
                />
                <path
                  d="M12 22c2.76 0 5.074-.914 6.765-2.12l-3.294-2.56c-.915.613-2.083.976-3.471.976-2.667 0-4.926-1.8-5.734-4.221H2.86v2.641A9.997 9.997 0 0 0 12 22Z"
                  fill="#34A853"
                />
                <path
                  d="M6.266 14.075A5.996 5.996 0 0 1 5.944 12c0-.721.124-1.42.322-2.075V7.284H2.86A9.997 9.997 0 0 0 2 12c0 1.612.385 3.139 1.06 4.716l3.206-2.641Z"
                  fill="#FBBC05"
                />
                <path
                  d="M12 5.704c1.501 0 2.85.516 3.91 1.53l2.93-2.93C17.07 2.654 14.756 2 12 2A9.997 9.997 0 0 0 2.86 7.284l3.406 2.641C7.074 7.504 9.333 5.704 12 5.704Z"
                  fill="#EA4335"
                />
              </svg>
            </span>
            Continue with Google
          </a>

          <p className="auth-page__switch">
            Already have an account? <Link to="/login">Sign in</Link>
          </p>
        </div>
      </section>
    </main>
  );
}
