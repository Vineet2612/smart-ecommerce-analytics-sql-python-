import type { Token } from "../types";
const base = import.meta.env.VITE_API_URL || "/api/v1";
let token = "";
let pending: Promise<Token> | null = null;
export function setToken(value: string) {
  token = value;
}
export class ApiError extends Error {
  constructor(
    message: string,
    public status: number,
  ) {
    super(message);
  }
}
export async function refresh(): Promise<Token> {
  if (!pending)
    pending = send<Token>("/auth/refresh", { method: "POST" }, false)
      .then((data) => {
        setToken(data.access_token);
        return data;
      })
      .finally(() => {
        pending = null;
      });
  return pending;
}
export async function send<T>(
  path: string,
  init: RequestInit = {},
  retry = true,
): Promise<T> {
  const response = await fetch(base + path, {
    ...init,
    credentials: "include",
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...init.headers,
    },
  });
  if (response.status === 401 && retry && !path.startsWith("/auth")) {
    await refresh();
    return send<T>(path, init, false);
  }
  const body = await response.json();
  if (!response.ok) {
    const detail = body.error?.details
      ?.map(
        (item: { field: string; message: string }) =>
          `${item.field}: ${item.message}`,
      )
      .join(" ");
    throw new ApiError(
      detail || body.error?.message || "Request failed.",
      response.status,
    );
  }
  return body as T;
}
export function post<T>(path: string, data?: unknown) {
  return send<T>(path, {
    method: "POST",
    ...(data === undefined ? {} : { body: JSON.stringify(data) }),
  });
}
