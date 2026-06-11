const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL ?? "";

function apiUrl(path: string) {
  const baseUrl = API_BASE_URL.replace(/\/$/, "");

  if (!baseUrl) {
    return path;
  }

  if (baseUrl.endsWith("/api") && path.startsWith("/api/")) {
    return `${baseUrl}${path.slice(4)}`;
  }

  return `${baseUrl}${path}`;
}

export async function createSearchJob(payload: unknown) {
  const response = await fetch(apiUrl("/api/search-jobs"), {
    method: "POST",
    headers: {
      "Content-Type": "application/json"
    },
    body: JSON.stringify(payload)
  });

  if (!response.ok) {
    throw new Error("Failed to create search job");
  }

  return response.json();
}
