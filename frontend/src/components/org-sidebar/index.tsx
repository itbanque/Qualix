import { useEffect, useRef, useState } from "react";
import { NavLink, useNavigate } from "react-router-dom";
import type { Org } from "../../models";
import { clearAuthToken, getCurrentUser } from "../../services/auth-service";
import { createOrg } from "../../services/org-service";
import "./styles.css";

interface OrgSidebarProps {
  orgs: Org[];
  selectedOrgId?: string;
}

export function OrgSidebar({ orgs, selectedOrgId }: OrgSidebarProps) {
  const navigate = useNavigate();
  const [userName, setUserName] = useState("");
  const [userEmail, setUserEmail] = useState("");
  const [menuOpen, setMenuOpen] = useState(false);
  const [workspaceMenuOpen, setWorkspaceMenuOpen] = useState(false);
  const [creatingWorkspace, setCreatingWorkspace] = useState(false);
  const [workspaceName, setWorkspaceName] = useState("");
  const [workspaceDescription, setWorkspaceDescription] = useState("");
  const [workspaceError, setWorkspaceError] = useState<string | null>(null);
  const [submittingWorkspace, setSubmittingWorkspace] = useState(false);
  const menuRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    let cancelled = false;

    async function loadCurrentUser() {
      try {
        const currentUser = await getCurrentUser();
        if (cancelled) {
          return;
        }

        setUserName(currentUser.full_name?.trim() || currentUser.email.split("@")[0] || "Workspace");
        setUserEmail(currentUser.email);
      } catch {
        if (cancelled) {
          return;
        }

        setUserName("Workspace");
        setUserEmail("");
      }
    }

    void loadCurrentUser();

    return () => {
      cancelled = true;
    };
  }, []);

  useEffect(() => {
    function handleClickOutside(event: MouseEvent) {
      if (!menuRef.current?.contains(event.target as Node)) {
        setMenuOpen(false);
      }
    }

    if (!menuOpen) {
      return;
    }

    document.addEventListener("mousedown", handleClickOutside);
    return () => {
      document.removeEventListener("mousedown", handleClickOutside);
    };
  }, [menuOpen]);

  const selectedOrg = orgs.find((org) => org.id === selectedOrgId) ?? orgs[0];
  const workspaceLabel = selectedOrg ? `${selectedOrg.name} Workspace` : "Workspace";

  function handleLogout() {
    clearAuthToken();
    window.location.assign("/login");
  }

  function openWorkspaceDialog() {
    setCreatingWorkspace(true);
    setWorkspaceError(null);
  }

  function closeWorkspaceDialog() {
    setCreatingWorkspace(false);
    setWorkspaceError(null);
    setWorkspaceName("");
    setWorkspaceDescription("");
  }

  async function handleCreateWorkspace() {
    if (!workspaceName.trim()) {
      setWorkspaceError("Workspace name is required.");
      return;
    }

    setSubmittingWorkspace(true);
    setWorkspaceError(null);

    try {
      const newOrg = await createOrg({
        name: workspaceName.trim(),
        description: workspaceDescription.trim() || null,
      });
      closeWorkspaceDialog();
      setMenuOpen(false);
      setWorkspaceMenuOpen(false);
      window.location.assign(`/orgs/${newOrg.id}`);
    } catch (error) {
      setWorkspaceError(error instanceof Error ? error.message : "Unable to create workspace.");
    } finally {
      setSubmittingWorkspace(false);
    }
  }

  return (
    <div className="org-sidebar" ref={menuRef}>
      <button
        aria-expanded={menuOpen}
        className="org-sidebar__workspace-trigger"
        onClick={() => setMenuOpen((current) => !current)}
        type="button"
      >
        <div className="org-sidebar__workspace-badge">Q</div>
        <div className="org-sidebar__workspace-copy">
          <strong>{workspaceLabel}</strong>
          <span>Current workspace</span>
        </div>
        <span className={`org-sidebar__workspace-caret${menuOpen ? " org-sidebar__workspace-caret--open" : ""}`}>
          ⌄
        </span>
      </button>

      {selectedOrgId ? (
        <nav className="org-sidebar__nav" aria-label="Workspace navigation">
          <NavLink
            className={({ isActive }) => `org-sidebar__nav-item${isActive ? " org-sidebar__nav-item--active" : ""}`}
            to={`/orgs/${selectedOrgId}`}
          >
            <span className="org-sidebar__nav-icon">⌂</span>
            <span>Home</span>
          </NavLink>
        </nav>
      ) : null}

      {menuOpen ? (
        <div className="org-sidebar__menu">
          <div className="org-sidebar__identity">
            <strong>{userName || selectedOrg?.name || "Workspace"}</strong>
            {userEmail ? <span>{userEmail}</span> : null}
          </div>

          <button
            className="org-sidebar__menu-item"
            onClick={() => {
              if (!selectedOrgId) {
                return;
              }

              setMenuOpen(false);
              navigate(`/orgs/${selectedOrgId}/members`);
            }}
            type="button"
          >
            <span className="org-sidebar__menu-icon">⋯</span>
            <span>Manage members</span>
          </button>

          <div
            className="org-sidebar__menu-group org-sidebar__menu-group--submenu"
            onMouseEnter={() => setWorkspaceMenuOpen(true)}
            onMouseLeave={() => setWorkspaceMenuOpen(false)}
          >
            <button
              className="org-sidebar__menu-item org-sidebar__menu-item--submenu"
              onClick={() => setWorkspaceMenuOpen((current) => !current)}
              type="button"
            >
              <span className="org-sidebar__menu-icon">⇄</span>
              <span>Switch workspaces</span>
              <span className="org-sidebar__submenu-caret">›</span>
            </button>

            {workspaceMenuOpen ? (
              <div className="org-sidebar__submenu">
                <nav className="org-sidebar__submenu-nav">
                  {orgs.map((org) => {
                    const isActive = org.id === selectedOrgId;
                    return (
                      <NavLink
                        key={org.id}
                        className={`org-sidebar__submenu-item${isActive ? " org-sidebar__submenu-item--active" : ""}`}
                        onClick={() => {
                          setMenuOpen(false);
                          setWorkspaceMenuOpen(false);
                        }}
                        to={`/orgs/${org.id}`}
                      >
                        <span className="org-sidebar__submenu-name">{org.name} Workspace</span>
                        {isActive ? <span className="org-sidebar__submenu-check">✓</span> : null}
                      </NavLink>
                    );
                  })}
                </nav>

                <button
                  className="org-sidebar__submenu-create"
                  onClick={openWorkspaceDialog}
                  type="button"
                >
                  <span className="org-sidebar__menu-icon">＋</span>
                  <span>Create new workspace</span>
                </button>
              </div>
            ) : null}
          </div>

          <button className="org-sidebar__menu-item" onClick={handleLogout} type="button">
            <span className="org-sidebar__menu-icon">↪</span>
            <span>Log out</span>
          </button>
        </div>
      ) : null}

      {creatingWorkspace ? (
        <div
          className="org-sidebar__dialog-backdrop"
          onClick={() => {
            if (!submittingWorkspace) {
              closeWorkspaceDialog();
            }
          }}
        >
          <form
            className="org-sidebar__dialog"
            onClick={(event) => event.stopPropagation()}
            onSubmit={(event) => {
              event.preventDefault();
              void handleCreateWorkspace();
            }}
          >
            <div className="org-sidebar__dialog-header">
              <strong>Create workspace</strong>
              <p>Set up a new workspace for projects, members, and test activity.</p>
            </div>

            <label className="org-sidebar__dialog-field">
              <span>Name</span>
              <input
                autoFocus
                maxLength={120}
                onChange={(event) => setWorkspaceName(event.target.value)}
                placeholder="Enter workspace name"
                required
                type="text"
                value={workspaceName}
              />
            </label>

            <label className="org-sidebar__dialog-field">
              <span>Description</span>
              <textarea
                onChange={(event) => setWorkspaceDescription(event.target.value)}
                placeholder="What teams, products, or environments will this workspace cover?"
                rows={3}
                value={workspaceDescription}
              />
            </label>

            {workspaceError ? <div className="org-sidebar__workspace-error">{workspaceError}</div> : null}

            <div className="org-sidebar__dialog-actions">
              <button
                className="org-sidebar__dialog-button org-sidebar__dialog-button--ghost"
                disabled={submittingWorkspace}
                onClick={closeWorkspaceDialog}
                type="button"
              >
                Cancel
              </button>
              <button
                className="org-sidebar__dialog-button org-sidebar__dialog-button--primary"
                disabled={submittingWorkspace}
                type="submit"
              >
                {submittingWorkspace ? "Creating..." : "Create workspace"}
              </button>
            </div>
          </form>
        </div>
      ) : null}
    </div>
  );
}
