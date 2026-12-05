export type SupportStatus =
  | "answered"
  | "needs_information"
  | "human_support";

export interface SupportRequestPayload {
  message: string;
}

export interface SupportApiResponse {
  request_id: string;
  status: SupportStatus;
  reply: string;
  sources?: string[];
}

export type ChatRole = "customer" | "assistant";

export interface ChatMessageItem {
  id: string;
  role: ChatRole;
  content: string;
  timestamp: string;
  status?: SupportStatus;
  sources?: string[];
}
