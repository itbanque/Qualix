import { Navigate, Route, Routes } from "react-router-dom";
import { hasAuthToken } from "./services/auth-service";
import { LoginPage } from "./pages/login";
import { RegisterPage } from "./pages/register";
import { OrgMembersPage } from "./pages/org-members";
import { OrgProjectsPage } from "./pages/org-projects";
import { NotFoundPage } from "./pages/not-found";

export function App() {
  const isAuthenticated = hasAuthToken();
  const orgPage = isAuthenticated ? <OrgProjectsPage /> : <Navigate to="/login" replace />;
  const membersPage = isAuthenticated ? <OrgMembersPage /> : <Navigate to="/login" replace />;

  return (
    <Routes>
      <Route path="/" element={<Navigate to={isAuthenticated ? "/orgs" : "/login"} replace />} />
      <Route path="/login" element={isAuthenticated ? <Navigate to="/orgs" replace /> : <LoginPage />} />
      <Route path="/register" element={isAuthenticated ? <Navigate to="/orgs" replace /> : <RegisterPage />} />
      <Route path="/orgs" element={orgPage} />
      <Route path="/orgs/:orgId" element={orgPage} />
      <Route path="/orgs/:orgId/members" element={membersPage} />
      <Route path="*" element={<NotFoundPage />} />
    </Routes>
  );
}
