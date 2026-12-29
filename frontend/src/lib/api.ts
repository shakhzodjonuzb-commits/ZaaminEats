const API_BASE = (import.meta.env.VITE_API_BASE_URL || "https://zaamineats.onrender.com/api/v1").replace(/\/$/, "");

export function getApiBase(): string {
  return API_BASE;
}

export function getStoredToken(): string | null {
  return localStorage.getItem("zaamineats_token");
}

export function setStoredToken(token: string | null): void {
  if (token) localStorage.setItem("zaamineats_token", token);
  else localStorage.removeItem("zaamineats_token");
}

export async function apiRequest<T>(
  path: string,
  options: RequestInit = {},
  token?: string | null
): Promise<T> {
  const activeToken = token ?? getStoredToken();
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...(options.headers as Record<string, string> | undefined),
  };
  if (activeToken) {
    headers["Authorization"] = `Bearer ${activeToken}`;
  }
  const resp = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers,
  });
  if (!resp.ok) {
    let msg = `So'rov xatosi (${resp.status})`;
    try {
      const data = await resp.json();
      if (data?.detail) msg = String(data.detail);
    } catch {
      // ignore json parse error
    }
    throw new Error(msg);
  }
  return (await resp.json()) as T;
}
