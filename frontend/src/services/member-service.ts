import { appConfig } from "../lib/config";
import type { OrgMember, OrgMemberRole, Org } from "../models";
import { getAuthToken, throwIfUnauthorized } from "./auth-service";

interface InviteMemberInput {
  email: string;
  role: OrgMemberRole;
}

interface UpdateMemberRoleInput {
  role: OrgMemberRole;
}

export async function getOrgMembers(orgId: string): Promise<OrgMember[]> {
  const authToken = getAuthToken();
  const response = await fetch(`${appConfig.apiBaseUrl}/v1/orgs/${orgId}/members`, {
    headers: authToken
      ? {
          Authorization: `Bearer ${authToken}`,
        }
      : undefined,
  });

  await throwIfUnauthorized(response, `Request failed with ${response.status}`);

  return (await response.json()) as OrgMember[];
}

export async function inviteOrgMember(orgId: string, member: InviteMemberInput): Promise<Org> {
  const authToken = getAuthToken();
  const response = await fetch(`${appConfig.apiBaseUrl}/v1/orgs/${orgId}/invite`, {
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
      members: [
        {
          email: member.email,
          role: member.role,
        },
      ],
    }),
  });

  await throwIfUnauthorized(response, `Request failed with ${response.status}`);

  return (await response.json()) as Org;
}

export async function updateOrgMemberRole(orgId: string, memberId: string, member: UpdateMemberRoleInput): Promise<OrgMember[]> {
  const authToken = getAuthToken();
  const response = await fetch(`${appConfig.apiBaseUrl}/v1/orgs/${orgId}/members/${memberId}`, {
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
      role: member.role,
    }),
  });

  await throwIfUnauthorized(response, `Request failed with ${response.status}`);

  return (await response.json()) as OrgMember[];
}

export async function deleteOrgMember(orgId: string, memberId: string): Promise<OrgMember[]> {
  const authToken = getAuthToken();
  const response = await fetch(`${appConfig.apiBaseUrl}/v1/orgs/${orgId}/members/${memberId}`, {
    method: "DELETE",
    headers: authToken
      ? {
          Authorization: `Bearer ${authToken}`,
        }
      : undefined,
  });

  await throwIfUnauthorized(response, `Request failed with ${response.status}`);

  return (await response.json()) as OrgMember[];
}
