import type { FormEvent, KeyboardEvent } from "react";

const SUGGESTED_QUESTIONS = [
  "Where is my order?",
  "Can I return my product?",
  "How long does shipping take?",
  "What payment methods do you accept?",
] as const;

interface ChatInputProps {
  value: string;
  onChange: (nextValue: string) => void;
  onSubmit: (message: string) => void;
  loading: boolean;
  hasActiveRequest: boolean;
  requestId: string | null;
}

export function ChatInput({
  value,
  onChange,
  onSubmit,
  loading,
  hasActiveRequest,
  requestId,
}: ChatInputProps) {
  function submitMessage() {
    const trimmed = value.trim();
    if (!trimmed || loading) {
      return;
    }
    onSubmit(trimmed);
  }

  function handleFormSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    submitMessage();
  }

  function handleKeyDown(event: KeyboardEvent<HTMLTextAreaElement>) {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      submitMessage();
    }
  }

  return (
    <div className="chat-input-area">
      <div className="suggested-questions" aria-label="Suggested questions">
        {SUGGESTED_QUESTIONS.map((question) => (
          <button
            key={question}
            type="button"
            className="suggested-chip"
            disabled={loading}
            onClick={() => onSubmit(question)}
          >
            {question}
          </button>
        ))}
      </div>

      <form className="chat-input-box" onSubmit={handleFormSubmit}>
        <label htmlFor="support-message-input" className="sr-only">
          Message North Support Assistant
        </label>
        <textarea
          id="support-message-input"
          className="chat-textarea"
          rows={1}
          value={value}
          onChange={(event) => onChange(event.target.value)}
          onKeyDown={handleKeyDown}
          placeholder={
            hasActiveRequest
              ? "Reply to this support request..."
              : "Ask about an order, return, shipping, or payment..."
          }
          disabled={loading}
        />

        <button
          type="submit"
          className="send-button"
          aria-label={loading ? "Sending message" : "Send message"}
          disabled={loading || !value.trim()}
        >
          <svg
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            strokeWidth="2"
            strokeLinecap="round"
            strokeLinejoin="round"
            width="16"
            height="16"
            aria-hidden="true"
          >
            <path d="M12 19V5" />
            <path d="M5 12l7-7 7 7" />
          </svg>
        </button>
      </form>

      <div className="support-card-footer">
        <span>
          {requestId
            ? `Linked to support request #${requestId}`
            : "A support request ID is created automatically on your first message."}
        </span>
        <span>Enter to send</span>
      </div>
    </div>
  );
}
