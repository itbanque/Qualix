import { useEffect, useState } from "react";
import { getOrg, getOrgs } from "../services/org-service";
import type { Org } from "../models";

interface OrgBrowserState {
  orgs: Org[];
  selectedOrg: Org | null;
  loading: boolean;
  error: string | null;
}

export function useOrgBrowser(selectedOrgId?: string) {
  const [state, setState] = useState<OrgBrowserState>({
    orgs: [],
    selectedOrg: null,
    loading: true,
    error: null,
  });
  const [reloadToken, setReloadToken] = useState(0);

  useEffect(() => {
    let cancelled = false;

    async function load() {
      setState((current) => ({ ...current, loading: true, error: null }));

      try {
        const orgs = await getOrgs();
        const resolvedId = selectedOrgId ?? orgs[0]?.id;
        const selectedOrg = resolvedId ? await getOrg(resolvedId) : null;

        if (resolvedId && !selectedOrg) {
          throw new Error("Unable to load the selected organization.");
        }

        if (cancelled) {
          return;
        }

        setState({
          orgs,
          selectedOrg: selectedOrg ?? null,
          loading: false,
          error: orgs.length ? null : "No organizations available.",
        });
      } catch (error) {
        if (cancelled) {
          return;
        }

        setState({
          orgs: [],
          selectedOrg: null,
          loading: false,
          error: error instanceof Error ? error.message : "Unable to load organizations.",
        });
      }
    }

    void load();

    return () => {
      cancelled = true;
    };
  }, [reloadToken, selectedOrgId]);

  return {
    ...state,
    reload: () => setReloadToken((current) => current + 1),
  };
}
