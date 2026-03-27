import { Link } from "react-router-dom";
import "./styles.css";

export function NotFoundPage() {
  return (
    <main className="not-found-page">
      <span>404</span>
      <h1>Page not found</h1>
      <p>The requested frontend route does not exist yet.</p>
      <Link to="/orgs">Return to organizations</Link>
    </main>
  );
}
