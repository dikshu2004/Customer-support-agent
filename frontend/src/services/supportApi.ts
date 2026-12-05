import type {
  SupportApiResponse,
  SupportRequestPayload,
  SupportStatus,
} from "../types/support";

/**
 * Base URL for the FastAPI backend.
 * Defaults to http://127.0.0.1:8000 (matching local FastAPI dev server)
 * and can be overridden via VITE_API_BASE_URL.
 */
const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL ?? "http://127.0.0.1:8000"
).replace(/\/+$/, "");

const VALID_STATUSES: ReadonlySet<SupportStatus> = new Set([
  "answered",
  "needs_information",
  "human_support",
]);

export class SupportApiError extends Error {
  statusCode?: number;

  constructor(message: string, statusCode?: number) {
    super(message);
    this.name = "SupportApiError";
    this.statusCode = statusCode;
  }
}

async function parseErrorDetail(response: Response): Promise<string> {
  try {
    const body = (await response.json()) as {
      detail?: unknown;
      message?: unknown;
    };
    if (typeof body.detail === "string" && body.detail.trim()) {
      return body.detail;
    }
    if (typeof body.message === "string" && body.message.trim()) {
      return body.message;
    }
  } catch {
    // Ignore JSON parse failures and fall back to status text.
  }

  return `Request failed with status ${response.status}. Please try again.`;
}

function normalizeSupportResponse(raw: unknown): SupportApiResponse {
  if (!raw || typeof raw !== "object") {
    throw new SupportApiError("Received an invalid response from the server.");
  }

  const record = raw as Record<string, unknown>;
  const requestId =
    typeof record.request_id === "string" ? record.request_id : "";
  const reply = typeof record.reply === "string" ? record.reply : "";
  const status =
    typeof record.status === "string" &&
    VALID_STATUSES.has(record.status as SupportStatus)
      ? (record.status as SupportStatus)
      : "answered";

  if (!requestId || !reply) {
    throw new SupportApiError(
      "Support response is missing required fields (request_id or reply)."
    );
  }

  const sources = Array.isArray(record.sources)
    ? record.sources.filter((item): item is string => typeof item === "string")
    : [];

  return {
    request_id: requestId,
    status,
    reply,
    sources,
  };
}

async function postSupportJson(
  url: string,
  payload: SupportRequestPayload
): Promise<SupportApiResponse> {
  let response: Response;

  try {
    response = await fetch(url, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(payload),
    });
  } catch {
    throw new SupportApiError(
      "Unable to reach the North Electronics support service. Please check that the backend server is running and try again."
    );
  }

  if (!response.ok) {
    const detail = await parseErrorDetail(response);
    throw new SupportApiError(detail, response.status);
  }

  const data: unknown = await response.json();
  return normalizeSupportResponse(data);
}

/**
 * Starts a new customer support conversation.
 * Endpoint: POST /api/support-requests
 */
export function createSupportRequest(
  message: string
): Promise<SupportApiResponse> {
  return postSupportJson(`${API_BASE_URL}/api/support-requests`, {
    message,
  });
}

/**
 * Sends a follow-up message in an existing support conversation.
 * Endpoint: POST /api/support-requests/{request_id}/messages
 */
export function sendSupportFollowUp(
  requestId: string,
  message: string
): Promise<SupportApiResponse> {
  return postSupportJson(
    `${API_BASE_URL}/api/support-requests/${encodeURIComponent(requestId)}/messages`,
    { message }
  );
}
