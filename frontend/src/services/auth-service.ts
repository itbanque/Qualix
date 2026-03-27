import { appConfig } from "../lib/config";

interface LoginResponse {
  access_token: string;
  token_type: string;
}

interface CurrentUser {
  id: string;
  email: string;
  full_name: string | null;
  is_active: boolean;
  created_at: string;
}

interface LoginInput {
  email: string;
  password: string;
}

interface RegisterInput {
  email: string;
  fullName: string;
  password: string;
}

export function getAuthToken() {
  return (
    window.localStorage.getItem(appConfig.authStorageKey) ??
    (import.meta.env.VITE_AUTH_TOKEN as string | undefined) ??
    ""
  );
}

export function hasAuthToken() {
  return Boolean(getAuthToken());
}

export function persistAuthToken(token: string) {
  window.localStorage.setItem(appConfig.authStorageKey, token);
}

export function clearAuthToken() {
  window.localStorage.removeItem(appConfig.authStorageKey);
}

export function redirectToLogin() {
  clearAuthToken();

  if (window.location.pathname !== "/login") {
    window.location.assign("/login");
  }
}

export function getGoogleLoginUrl() {
  return `${appConfig.apiBaseUrl}/v1/user/google/login`;
}

export async function getResponseDetail(response: Response, fallback: string): Promise<string> {
  let detail = fallback;

  try {
    const payload = (await response.json()) as { detail?: string };
    if (payload.detail) {
      detail = payload.detail;
    }
  } catch {
    // ignore non-JSON error bodies
  }

  return detail;
}

export async function throwIfUnauthorized(response: Response, fallback: string): Promise<void> {
  if (response.ok) {
    return;
  }

  const detail = await getResponseDetail(response, fallback);

  if (response.status === 401) {
    redirectToLogin();
  }

  throw new Error(detail);
}

export async function getCurrentUser(): Promise<CurrentUser> {
  const authToken = getAuthToken();
  const response = await fetch(`${appConfig.apiBaseUrl}/v1/user/me`, {
    headers: authToken
      ? {
          Authorization: `Bearer ${authToken}`,
        }
      : undefined,
  });

  await throwIfUnauthorized(response, "Unable to load current user.");

  return (await response.json()) as CurrentUser;
}

export async function loginWithEmail({ email, password }: LoginInput): Promise<LoginResponse> {
  const searchParams = new URLSearchParams({ email, password });
  const response = await fetch(`${appConfig.apiBaseUrl}/v1/user/email/login?${searchParams.toString()}`, {
    method: "POST",
  });

  if (!response.ok) {
    throw new Error(await getResponseDetail(response, "Unable to sign in."));
  }

  return (await response.json()) as LoginResponse;
}

export async function registerWithEmail({ email, fullName, password }: RegisterInput): Promise<void> {
  const response = await fetch(`${appConfig.apiBaseUrl}/v1/user/email/register`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      email,
      full_name: fullName,
      password,
    }),
  });

  if (!response.ok) {
    throw new Error(await getResponseDetail(response, "Unable to create account."));
  }
}
