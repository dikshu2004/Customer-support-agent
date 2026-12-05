import { useEffect, useRef } from "react";
import type { ChatMessageItem } from "../types/support";
import { ChatMessage } from "./ChatMessage";
import { LoadingIndicator } from "./LoadingIndicator";

interface ChatWindowProps {
  messages: ChatMessageItem[];
  loading: boolean;
  error: string | null;
  onRetryLast?: () => void;
  onDismissError: () => void;
}

export function ChatWindow({
  messages,
  loading,
  error,
  onRetryLast,
  onDismissError,
}: ChatWindowProps) {
  const endRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth", block: "end" });
  }, [messages.length, loading, error]);

  return (
    <div
      className="chat-window"
      role="log"
      aria-label="Support conversation"
      aria-live="polite"
    >
      <div className="chat-messages-list">
        {messages.map((message) => (
          <ChatMessage key={message.id} message={message} />
        ))}

        {loading && <LoadingIndicator />}

        {error && (
          <div className="chat-error-banner" role="alert">
            <div className="chat-error-body">
              <strong>Unable to complete request</strong>
              <p>{error}</p>
            </div>
            <div className="chat-error-actions">
              {onRetryLast && (
                <button
                  type="button"
                  className="error-retry-btn"
                  onClick={onRetryLast}
                  disabled={loading}
                >
                  Retry
                </button>
              )}
              <button
                type="button"
                className="error-dismiss-btn"
                onClick={onDismissError}
                aria-label="Dismiss error"
              >
                Dismiss
              </button>
            </div>
          </div>
        )}

        <div ref={endRef} />
      </div>
    </div>
  );
}
