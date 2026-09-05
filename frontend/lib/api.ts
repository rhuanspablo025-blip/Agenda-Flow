function getApiUrl(): string {
  const apiUrl = process.env.NEXT_PUBLIC_API_URL;

  if (!apiUrl) {
    throw new Error("NEXT_PUBLIC_API_URL must be configured.");
  }

  if (process.env.NODE_ENV === "production" && apiUrl.includes("localhost")) {
    throw new Error("NEXT_PUBLIC_API_URL cannot use localhost in production.");
  }

  return apiUrl.replace(/\/$/, "");
}

export async function apiFetch(path: string, init?: RequestInit): Promise<Response> {
  return fetch(`${getApiUrl()}${path}`, {
    ...init,
    headers: {
      Accept: "application/json",
      ...init?.headers,
    },
  });
}

export async function authenticatedFetch(path: string, token: string, init?: RequestInit): Promise<Response> {
  return apiFetch(path, {
    ...init,
    headers: {
      Authorization: `Bearer ${token}`,
      ...init?.headers,
    },
  });
}