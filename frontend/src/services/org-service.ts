import { appConfig } from "../lib/config";
import type { Org } from "../models";
import { getAuthToken, throwIfUnauthorized } from "./auth-service";

async function requestJson<T>(path: string): Promise<T> {
  const authToken = getAuthToken();
  const response = await fetch(`${appConfig.apiBaseUrl}${path}`, {
    headers: authToken
      ? {
          Authorization: `Bearer ${authToken}`,
        }
      : undefined,
  });

  await throwIfUnauthorized(response, `Request failed with ${response.status}`);

  return (await response.json()) as T;
}

export async function getOrgs(): Promise<Org[]> {
  return requestJson<Org[]>("/v1/orgs");
}

export async function getOrg(orgId: string): Promise<Org | null> {
  try {
    return await requestJson<Org>(`/v1/orgs/${orgId}`);
  } catch {
    return null;
  }
}

export async function createOrg(org: { name: string; description?: string | null }): Promise<Org> {
  const authToken = getAuthToken();
  const response = await fetch(`${appConfig.apiBaseUrl}/v1/orgs`, {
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
      name: org.name,
      description: org.description ?? null,
    }),
  });

  await throwIfUnauthorized(response, `Request failed with ${response.status}`);

  return (await response.json()) as Org;
}
