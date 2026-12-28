const API_BASE = (import.meta.env.VITE_API_BASE_URL || "").replace(/\/+$/, "");
export function apiUrl(path: string): string {
  return API_BASE + path;
}
export async function api<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(apiUrl(path), init);
  if (!response.ok) throw new ApiError(response.status);
  return response.json() as Promise<T>;
}

export class ApiError extends Error {
  constructor(readonly status: number) {
    super("HTTP " + status);
  }
}
