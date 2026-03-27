export type OrgMemberRole = "owner" | "member" | "viewer";

export interface OrgMember {
  id: string;
  email: string;
  full_name: string | null;
  role: OrgMemberRole;
  is_creator: boolean;
}
