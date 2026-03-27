import { appConfig } from "../lib/config";
import type { Project } from "../models";
import { getAuthToken, throwIfUnauthorized } from "./auth-service";

interface CreateProjectInput {
  orgId: string;
  name: string;
  description?: string;
}

interface UpdateProjectInput {
  name?: string;
  description?: string;
}

export async function createProject(project: CreateProjectInput): Promise<Project> {
  const authToken = getAuthToken();
  const response = await fetch(`${appConfig.apiBaseUrl}/v1/projects`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      ...(authToken
        ? {
            Authorization: `Bearer ${authToken}`,
          }
        : {}),
    },
    body: JSON.stringify({
      org_id: project.orgId,
      name: project.name,
      description: project.description?.trim() || null,
    }),
  });

  await throwIfUnauthorized(response, `Request failed with ${response.status}`);

  return (await response.json()) as Project;
}

export async function updateProject(projectId: string, project: UpdateProjectInput): Promise<Project> {
  const authToken = getAuthToken();
  const response = await fetch(`${appConfig.apiBaseUrl}/v1/projects/${projectId}`, {
    method: "PUT",
    headers: {
      "Content-Type": "application/json",
      ...(authToken
        ? {
            Authorization: `Bearer ${authToken}`,
          }
        : {}),
    },
    body: JSON.stringify({
      ...(project.name !== undefined ? { name: project.name } : {}),
      ...(project.description !== undefined ? { description: project.description?.trim() || null } : {}),
    }),
  });

  await throwIfUnauthorized(response, `Request failed with ${response.status}`);

  return (await response.json()) as Project;
}

export async function deleteProject(projectId: string): Promise<void> {
  const authToken = getAuthToken();
  const response = await fetch(`${appConfig.apiBaseUrl}/v1/projects/${projectId}`, {
    method: "DELETE",
    headers: authToken
      ? {
          Authorization: `Bearer ${authToken}`,
        }
      : undefined,
  });

  await throwIfUnauthorized(response, `Request failed with ${response.status}`);
}
