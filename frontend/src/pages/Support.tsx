import { ChatInput } from "../components/ChatInput";
import { ChatWindow } from "../components/ChatWindow";
import { NorthSupportLogo } from "../components/NorthSupportLogo";
import { RequestStatus } from "../components/RequestStatus";
import type { ChatMessageItem, SupportStatus } from "../types/support";

interface SupportProps {
  messages: ChatMessageItem[];
  requestId: string | null;
  status: SupportStatus | null;
  draft: string;
  loading: boolean;
  error: string | null;
  canRetry: boolean;
  onDraftChange: (value: string) => void;
  onSendMessage: (message: string) => void;
  onRetryLast: () => void;
  onDismissError: () => void;
  onNewRequest: () => void;
}

export function Support({
  messages,
  requestId,
  status,
  draft,
  loading,
  error,
  canRetry,
  onDraftChange,
  onSendMessage,
  onRetryLast,
  onDismissError,
  onNewRequest,
}: SupportProps) {
  return (
    <section className="support-page" aria-labelledby="support-heading">
      <div className="support-header">
        <div className="support-header-logo">
          <NorthSupportLogo size="lg" showWordmark={false} />
        </div>
        <span className="support-eyebrow">North Electronics Support</span>
        <h1 id="support-heading" className="support-title">
          Customer Support
        </h1>
        <p className="support-subtitle">
          Ask about orders, returns, shipping timelines, or store policies.
        </p>
      </div>

      <div className="support-workspace">
        <div className="chat-card">
          <RequestStatus
            requestId={requestId}
            status={status}
            onNewRequest={onNewRequest}
            disabled={loading}
          />

          <ChatWindow
            messages={messages}
            loading={loading}
            error={error}
            onRetryLast={canRetry ? onRetryLast : undefined}
            onDismissError={onDismissError}
          />

          <ChatInput
            value={draft}
            onChange={onDraftChange}
            onSubmit={onSendMessage}
            loading={loading}
            hasActiveRequest={Boolean(requestId)}
            requestId={requestId}
          />
        </div>
      </div>
    </section>
  );
}
