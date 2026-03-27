import { FormEvent, useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { AppShell } from "../../components/app-shell";
import { OrgSidebar } from "../../components/org-sidebar";
import { ProjectCard } from "../../components/project-card";
import { useOrgBrowser } from "../../hooks/use-org-browser";
import type { Project } from "../../models";
import { createProject, deleteProject, updateProject } from "../../services/project-service";

export function OrgProjectsPage() {
  const params = useParams<{ orgId: string }>();
  const navigate = useNavigate();
  const selectedOrgId = params.orgId;
  const { orgs, selectedOrg, loading, error, reload } = useOrgBrowser(selectedOrgId);
  const [isCreatingProject, setIsCreatingProject] = useState(false);
  const [projectName, setProjectName] = useState("");
  const [projectDescription, setProjectDescription] = useState("");
  const [projectError, setProjectError] = useState<string | null>(null);
  const [submittingProject, setSubmittingProject] = useState(false);
  const [editingProject, setEditingProject] = useState<Project | null>(null);
  const [deletingProject, setDeletingProject] = useState<Project | null>(null);

  useEffect(() => {
    if (!params.orgId && orgs[0]) {
      navigate(`/orgs/${orgs[0].id}`, { replace: true });
    }
  }, [navigate, orgs, params.orgId]);

  async function handleCreateProject(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();

    if (!selectedOrg) {
      return;
    }

    setSubmittingProject(true);
    setProjectError(null);

    try {
      await createProject({
        orgId: selectedOrg.id,
        name: projectName,
        description: projectDescription,
      });
      closeProjectModal();
      reload();
    } catch (createError) {
      setProjectError(createError instanceof Error ? createError.message : "Unable to create project.");
    } finally {
      setSubmittingProject(false);
    }
  }

  function openProjectModal() {
    setProjectError(null);
    setIsCreatingProject(true);
  }

  function closeProjectModal() {
    if (submittingProject) {
      return;
    }

    setIsCreatingProject(false);
    setProjectError(null);
    setProjectName("");
    setProjectDescription("");
  }

  function openEditProjectModal(project: Project) {
    setProjectError(null);
    setProjectName(project.name);
    setProjectDescription(project.description ?? "");
    setEditingProject(project);
  }

  function closeEditProjectModal() {
    if (submittingProject) {
      return;
    }

    setEditingProject(null);
    setProjectError(null);
    setProjectName("");
    setProjectDescription("");
  }

  async function handleUpdateProject(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();

    if (!editingProject) {
      return;
    }

    setSubmittingProject(true);
    setProjectError(null);

    try {
      await updateProject(editingProject.id, {
        name: projectName,
        description: projectDescription,
      });
      closeEditProjectModal();
      reload();
    } catch (updateError) {
      setProjectError(updateError instanceof Error ? updateError.message : "Unable to update project.");
    } finally {
      setSubmittingProject(false);
    }
  }

  async function handleDeleteProject() {
    if (!deletingProject) {
      return;
    }

    setSubmittingProject(true);
    setProjectError(null);

    try {
      await deleteProject(deletingProject.id);
      setDeletingProject(null);
      reload();
    } catch (deleteError) {
      setProjectError(deleteError instanceof Error ? deleteError.message : "Unable to delete project.");
    } finally {
      setSubmittingProject(false);
    }
  }

  return (
    <AppShell sidebar={<OrgSidebar orgs={orgs} selectedOrgId={selectedOrg?.id} />}>
      <section className="org-projects-page">
        {loading ? <div className="org-projects-page__empty">Loading organizations and projects...</div> : null}
        {error ? <div className="org-projects-page__empty">{error}</div> : null}

        {!loading && !error && selectedOrg ? (
          <div className="org-projects-page__section-heading">
            <div>
              <h3>Active Projects</h3>
              <p>Projects in {selectedOrg.name}</p>
            </div>
            <button
              className="org-projects-page__add-button"
              onClick={openProjectModal}
              type="button"
            >
              Add Project
            </button>
          </div>
        ) : null}

        {!loading && !error && selectedOrg && isCreatingProject ? (
          <div className="org-projects-page__modal-backdrop" onClick={closeProjectModal}>
            <form
              className="org-projects-page__modal"
              onClick={(event) => event.stopPropagation()}
              onSubmit={handleCreateProject}
            >
              <div className="org-projects-page__modal-header">
                <div>
                  <h3>Create Project</h3>
                  <p>Add a new project to {selectedOrg.name}.</p>
                </div>
              </div>

              <label>
                <span>Project name</span>
                <input
                  autoFocus
                  maxLength={120}
                  onChange={(event) => setProjectName(event.target.value)}
                  placeholder="Enter project name"
                  required
                  type="text"
                  value={projectName}
                />
              </label>

              <label>
                <span>Description</span>
                <textarea
                  onChange={(event) => setProjectDescription(event.target.value)}
                  placeholder="What is this project testing, shipping, or tracking?"
                  rows={3}
                  value={projectDescription}
                />
              </label>

              {projectError ? <div className="org-projects-page__form-error">{projectError}</div> : null}

              <div className="org-projects-page__modal-actions">
                <button
                  className="org-projects-page__modal-button org-projects-page__modal-button--secondary"
                  onClick={closeProjectModal}
                  type="button"
                >
                  Cancel
                </button>
                <button
                  className="org-projects-page__modal-button org-projects-page__modal-button--primary"
                  disabled={submittingProject}
                  type="submit"
                >
                  {submittingProject ? "Creating..." : "Create Project"}
                </button>
              </div>
            </form>
          </div>
        ) : null}

        {!loading && !error && selectedOrg ? (
          <div className="org-projects-page__grid">
            {selectedOrg.projects.map((project) => (
              <ProjectCard
                key={project.id}
                onDelete={(targetProject) => {
                  setProjectError(null);
                  setDeletingProject(targetProject);
                }}
                onEdit={openEditProjectModal}
                project={project}
              />
            ))}
          </div>
        ) : null}

        {editingProject ? (
          <div className="org-projects-page__modal-backdrop" onClick={closeEditProjectModal}>
            <form
              className="org-projects-page__modal"
              onClick={(event) => event.stopPropagation()}
              onSubmit={handleUpdateProject}
            >
              <div className="org-projects-page__modal-header">
                <div>
                  <h3>Edit Project</h3>
                  <p>Update project details for {editingProject.name}.</p>
                </div>
              </div>

              <label>
                <span>Project name</span>
                <input
                  autoFocus
                  maxLength={120}
                  onChange={(event) => setProjectName(event.target.value)}
                  placeholder="Enter project name"
                  required
                  type="text"
                  value={projectName}
                />
              </label>

              <label>
                <span>Description</span>
                <textarea
                  onChange={(event) => setProjectDescription(event.target.value)}
                  placeholder="What is this project testing, shipping, or tracking?"
                  rows={3}
                  value={projectDescription}
                />
              </label>

              {projectError ? <div className="org-projects-page__form-error">{projectError}</div> : null}

              <div className="org-projects-page__modal-actions">
                <button
                  className="org-projects-page__modal-button org-projects-page__modal-button--secondary"
                  onClick={closeEditProjectModal}
                  type="button"
                >
                  Cancel
                </button>
                <button
                  className="org-projects-page__modal-button org-projects-page__modal-button--primary"
                  disabled={submittingProject}
                  type="submit"
                >
                  {submittingProject ? "Saving..." : "Save Changes"}
                </button>
              </div>
            </form>
          </div>
        ) : null}

        {deletingProject ? (
          <div
            className="org-projects-page__modal-backdrop"
            onClick={() => {
              if (!submittingProject) {
                setDeletingProject(null);
                setProjectError(null);
              }
            }}
          >
            <div className="org-projects-page__modal org-projects-page__modal--compact" onClick={(event) => event.stopPropagation()}>
              <div className="org-projects-page__modal-header">
                <div>
                  <h3>Delete Project</h3>
                  <p>This will permanently remove {deletingProject.name}.</p>
                </div>
              </div>

              {projectError ? <div className="org-projects-page__form-error">{projectError}</div> : null}

              <div className="org-projects-page__modal-actions">
                <button
                  className="org-projects-page__modal-button org-projects-page__modal-button--secondary"
                  onClick={() => {
                    setDeletingProject(null);
                    setProjectError(null);
                  }}
                  type="button"
                >
                  Cancel
                </button>
                <button
                  className="org-projects-page__modal-button org-projects-page__modal-button--danger"
                  disabled={submittingProject}
                  onClick={() => void handleDeleteProject()}
                  type="button"
                >
                  {submittingProject ? "Deleting..." : "Delete Project"}
                </button>
              </div>
            </div>
          </div>
        ) : null}
      </section>
    </AppShell>
  );
}
