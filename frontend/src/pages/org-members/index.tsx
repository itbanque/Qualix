import { FormEvent, useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { AppShell } from "../../components/app-shell";
import { OrgSidebar } from "../../components/org-sidebar";
import { useOrgBrowser } from "../../hooks/use-org-browser";
import type { OrgMember, OrgMemberRole } from "../../models";
import { getCurrentUser } from "../../services/auth-service";
import { deleteOrgMember, getOrgMembers, inviteOrgMember, updateOrgMemberRole } from "../../services/member-service";

function formatRole(role: OrgMemberRole) {
  return role.charAt(0).toUpperCase() + role.slice(1);
}

function getInitials(member: OrgMember) {
  const source = member.full_name?.trim() || member.email;
  const parts = source.split(/\s+/).filter(Boolean);

  if (parts.length >= 2) {
    return `${parts[0][0]}${parts[1][0]}`.toUpperCase();
  }

  return source.slice(0, 2).toUpperCase();
}

export function OrgMembersPage() {
  const params = useParams<{ orgId: string }>();
  const navigate = useNavigate();
  const selectedOrgId = params.orgId;
  const { orgs, selectedOrg, loading, error } = useOrgBrowser(selectedOrgId);
  const [members, setMembers] = useState<OrgMember[]>([]);
  const [membersLoading, setMembersLoading] = useState(true);
  const [membersError, setMembersError] = useState<string | null>(null);
  const [currentUserId, setCurrentUserId] = useState<string | null>(null);
  const [inviteModalOpen, setInviteModalOpen] = useState(false);
  const [inviteEmail, setInviteEmail] = useState("");
  const [inviteRole, setInviteRole] = useState<OrgMemberRole>("member");
  const [inviteError, setInviteError] = useState<string | null>(null);
  const [submittingInvite, setSubmittingInvite] = useState(false);
  const [actionError, setActionError] = useState<string | null>(null);
  const [busyMemberId, setBusyMemberId] = useState<string | null>(null);
  const [toastMessage, setToastMessage] = useState<string | null>(null);

  useEffect(() => {
    if (!params.orgId && orgs[0]) {
      navigate(`/orgs/${orgs[0].id}/members`, { replace: true });
    }
  }, [navigate, orgs, params.orgId]);

  useEffect(() => {
    let cancelled = false;

    async function loadCurrentUser() {
      try {
        const currentUser = await getCurrentUser();
        if (!cancelled) {
          setCurrentUserId(currentUser.id);
        }
      } catch {
        if (!cancelled) {
          setCurrentUserId(null);
        }
      }
    }

    void loadCurrentUser();

    return () => {
      cancelled = true;
    };
  }, []);

  useEffect(() => {
    let cancelled = false;

    async function loadMembers() {
      if (!selectedOrg?.id) {
        setMembers([]);
        setMembersLoading(false);
        return;
      }

      setMembersLoading(true);
      setMembersError(null);

      try {
        const nextMembers = await getOrgMembers(selectedOrg.id);
        if (cancelled) {
          return;
        }

        setMembers(nextMembers);
      } catch (loadError) {
        if (cancelled) {
          return;
        }

        setMembers([]);
        setMembersError(loadError instanceof Error ? loadError.message : "Unable to load members.");
      } finally {
        if (!cancelled) {
          setMembersLoading(false);
        }
      }
    }

    void loadMembers();

    return () => {
      cancelled = true;
    };
  }, [selectedOrg?.id]);

  useEffect(() => {
    if (!toastMessage) {
      return;
    }

    const timeoutId = window.setTimeout(() => {
      setToastMessage(null);
    }, 2600);

    return () => {
      window.clearTimeout(timeoutId);
    };
  }, [toastMessage]);

  async function handleInviteMember(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();

    if (!selectedOrg?.id) {
      return;
    }

    setSubmittingInvite(true);
    setInviteError(null);

    try {
      await inviteOrgMember(selectedOrg.id, {
        email: inviteEmail.trim(),
        role: inviteRole,
      });
      setInviteEmail("");
      setInviteRole("member");
      setInviteModalOpen(false);
      setMembers(await getOrgMembers(selectedOrg.id));
    } catch (submitError) {
      setInviteError(submitError instanceof Error ? submitError.message : "Unable to invite member.");
    } finally {
      setSubmittingInvite(false);
    }
  }

  const currentMember = currentUserId ? members.find((member) => member.id === currentUserId) : undefined;
  const canManageMembers = currentMember?.is_creator || currentMember?.role === "owner";

  function openInviteModal() {
    setInviteError(null);
    setInviteModalOpen(true);
  }

  function closeInviteModal() {
    if (submittingInvite) {
      return;
    }

    setInviteModalOpen(false);
    setInviteError(null);
    setInviteEmail("");
    setInviteRole("member");
  }

  async function handleRoleChange(memberId: string, role: OrgMemberRole) {
    if (!selectedOrg?.id) {
      return;
    }

    const targetMember = members.find((member) => member.id === memberId);
    setBusyMemberId(memberId);
    setActionError(null);

    try {
      setMembers(await updateOrgMemberRole(selectedOrg.id, memberId, { role }));
      setToastMessage(`${targetMember?.full_name?.trim() || targetMember?.email || "Member"} is now ${formatRole(role)}.`);
    } catch (submitError) {
      setActionError(submitError instanceof Error ? submitError.message : "Unable to update member role.");
    } finally {
      setBusyMemberId(null);
    }
  }

  async function handleRemoveMember(memberId: string) {
    if (!selectedOrg?.id) {
      return;
    }

    const targetMember = members.find((member) => member.id === memberId);
    setBusyMemberId(memberId);
    setActionError(null);

    try {
      setMembers(await deleteOrgMember(selectedOrg.id, memberId));
      setToastMessage(`${targetMember?.full_name?.trim() || targetMember?.email || "Member"} was removed.`);
    } catch (submitError) {
      setActionError(submitError instanceof Error ? submitError.message : "Unable to remove member.");
    } finally {
      setBusyMemberId(null);
    }
  }

  return (
    <AppShell sidebar={<OrgSidebar orgs={orgs} selectedOrgId={selectedOrg?.id} />}>
      <section className="org-members-page">
        {toastMessage ? <div className="org-members-page__toast">{toastMessage}</div> : null}
        {loading ? <div className="org-members-page__empty">Loading workspace details...</div> : null}
        {error ? <div className="org-members-page__empty">{error}</div> : null}

        {!loading && !error && selectedOrg ? (
          <>
            <div className="org-members-page__header">
              <div>
                <h2>Manage Members</h2>
                <p>Invite teammates and review access for {selectedOrg.name}.</p>
              </div>
              {canManageMembers ? (
                <button className="org-members-page__invite-button" onClick={openInviteModal} type="button">
                  Invite Member
                </button>
              ) : null}
            </div>

            <div className="org-members-page__panel">
              <div className="org-members-page__panel-heading">
                <h3>Workspace Members</h3>
                <p>People who can access this workspace right now.</p>
              </div>

              {membersLoading ? <div className="org-members-page__empty">Loading members...</div> : null}
              {membersError ? <div className="org-members-page__error">{membersError}</div> : null}
              {actionError ? <div className="org-members-page__error">{actionError}</div> : null}

              {!membersLoading && !membersError ? (
                <div className="org-members-page__member-list">
                  {members.map((member) => (
                    <article className="org-members-page__member-card" key={member.id}>
                      <div className="org-members-page__member-main">
                        <div className="org-members-page__member-avatar" aria-hidden="true">
                          {getInitials(member)}
                        </div>
                        <div className="org-members-page__member-copy">
                          <strong>{member.full_name?.trim() || member.email}</strong>
                          <span>{member.email}</span>
                        </div>
                      </div>
                      <div className="org-members-page__member-side">
                        <div className="org-members-page__member-meta">
                          {!canManageMembers || member.is_creator ? (
                            <span className="org-members-page__role-badge">{formatRole(member.role)}</span>
                          ) : null}
                          {member.is_creator ? <span className="org-members-page__creator-badge">Creator</span> : null}
                        </div>
                        {canManageMembers && !member.is_creator ? (
                          <div className="org-members-page__member-actions">
                            <select
                              aria-label={`Change role for ${member.email}`}
                              className="org-members-page__member-select"
                              disabled={busyMemberId === member.id}
                              onChange={(event) => void handleRoleChange(member.id, event.target.value as OrgMemberRole)}
                              value={member.role}
                            >
                              <option value="member">Member</option>
                              <option value="viewer">Viewer</option>
                              <option value="owner">Owner</option>
                            </select>
                            <button
                              className="org-members-page__member-remove"
                              disabled={busyMemberId === member.id}
                              onClick={() => void handleRemoveMember(member.id)}
                              type="button"
                            >
                              Remove
                            </button>
                          </div>
                        ) : null}
                      </div>
                    </article>
                  ))}
                </div>
              ) : null}
            </div>

            {inviteModalOpen ? (
              <div className="org-members-page__modal-backdrop" onClick={closeInviteModal}>
                <form
                  className="org-members-page__modal"
                  onClick={(event) => event.stopPropagation()}
                  onSubmit={handleInviteMember}
                >
                  <div className="org-members-page__modal-header">
                    <div>
                      <h3>Invite Member</h3>
                      <p>Add an existing user to this workspace.</p>
                    </div>
                  </div>

                  <label>
                    <span>Email</span>
                    <input
                      autoComplete="email"
                      autoFocus
                      onChange={(event) => setInviteEmail(event.target.value)}
                      placeholder="teammate@company.com"
                      required
                      type="email"
                      value={inviteEmail}
                    />
                  </label>

                  <label>
                    <span>Role</span>
                    <select onChange={(event) => setInviteRole(event.target.value as OrgMemberRole)} value={inviteRole}>
                      <option value="member">Member</option>
                      <option value="viewer">Viewer</option>
                      <option value="owner">Owner</option>
                    </select>
                  </label>

                  {inviteError ? <div className="org-members-page__error">{inviteError}</div> : null}

                  <div className="org-members-page__modal-actions">
                    <button
                      className="org-members-page__modal-button org-members-page__modal-button--secondary"
                      onClick={closeInviteModal}
                      type="button"
                    >
                      Cancel
                    </button>
                    <button
                      className="org-members-page__modal-button org-members-page__modal-button--primary"
                      disabled={submittingInvite}
                      type="submit"
                    >
                      {submittingInvite ? "Sending invite..." : "Invite Member"}
                    </button>
                  </div>
                </form>
              </div>
            ) : null}
          </>
        ) : null}
      </section>
    </AppShell>
  );
}
