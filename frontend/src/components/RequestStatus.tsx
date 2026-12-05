import { useState } from "react";
import type { SupportStatus } from "../types/support";

interface RequestStatusProps {
  requestId: string | null;
  status: SupportStatus | null;
  onNewRequest: () => void;
  disabled?: boolean;
}

const STATUS_META: Record<
  SupportStatus,
  { label: string; className: string; description: string }
> = {
  answered: {
    label: "Answered",
    className: "status-answered",
    description: "Resolved with store policy or order guidance.",
  },
  needs_information: {
    label: "Needs Information",
    className: "status-needs-info",
    description: "Additional details are needed to continue.",
  },
  human_support: {
    label: "Human Support",
    className: "status-human",
    description: "Escalated for review by a human support specialist.",
  },
};

export function RequestStatus({
  requestId,
  status,
  onNewRequest,
  disabled = false,
}: RequestStatusProps) {
  const [copied, setCopied] = useState(false);

  async function handleCopyId() {
    if (!requestId) {
      return;
    }
    try {
      await navigator.clipboard.writeText(requestId);
      setCopied(true);
      window.setTimeout(() => setCopied(false), 1800);
    } catch {
      // Clipboard API unavailable; ignore gracefully.
    }
  }

  const statusMeta = status ? STATUS_META[status] : null;

  return (
    <div className="request-status-bar" aria-label="Support request status">
      <div className="assistant-bar-left">
        <span className="assistant-monogram" aria-hidden="true">
          N
        </span>
        <span className="assistant-bar-title">North Support Assistant</span>
      </div>

      <div className="request-meta-controls">
        {requestId && (
          <button
            type="button"
            className="request-id-pill"
            onClick={handleCopyId}
            title="Click to copy Request ID"
            aria-label={`Request ${requestId}. Click to copy.`}
          >
            <span>{copied ? "Copied" : `#${requestId}`}</span>
          </button>
        )}

        {statusMeta ? (
          <span
            className={`status-badge ${statusMeta.className}`}
            title={statusMeta.description}
          >
            <span className="status-dot" aria-hidden="true" />
            {statusMeta.label}
          </span>
        ) : (
          <span className="status-badge status-idle">
            <span className="status-dot" aria-hidden="true" />
            Ready
          </span>
        )}

        {requestId && (
          <button
            type="button"
            className="new-request-btn"
            onClick={onNewRequest}
            disabled={disabled}
          >
            New request
          </button>
        )}
      </div>
    </div>
  );
}
