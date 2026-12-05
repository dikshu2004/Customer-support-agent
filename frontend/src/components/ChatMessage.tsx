import type { ChatMessageItem } from "../types/support";

interface ChatMessageProps {
  message: ChatMessageItem;
}

export function ChatMessage({ message }: ChatMessageProps) {
  const isCustomer = message.role === "customer";
  const hasSources =
    !isCustomer && Array.isArray(message.sources) && message.sources.length > 0;

  if (isCustomer) {
    return (
      <div className="chat-row chat-row-customer">
        <div className="customer-message-stack">
          <div className="chat-bubble chat-bubble-customer">
            <p className="chat-content">{message.content}</p>
          </div>
          <span className="chat-time-outside">{message.timestamp}</span>
        </div>
      </div>
    );
  }

  return (
    <div className="chat-row chat-row-assistant">
      <div className="chat-avatar" aria-hidden="true">
        N
      </div>

      <div className="chat-bubble chat-bubble-assistant">
        <p className="chat-content">{message.content}</p>

        {hasSources && (
          <div className="chat-sources" aria-label="Policy sources">
            <span className="sources-label">Sources</span>
            {message.sources!.map((source) => (
              <span key={source} className="source-pill">
                {source}
              </span>
            ))}
          </div>
        )}

        <div className="chat-bubble-meta">
          <span className="chat-time">{message.timestamp}</span>
        </div>
      </div>
    </div>
  );
}
