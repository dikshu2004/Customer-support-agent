export function LoadingIndicator() {
  return (
    <div
      className="chat-row chat-row-assistant"
      role="status"
      aria-live="polite"
      aria-label="North Support Assistant is typing"
    >
      <div className="chat-avatar" aria-hidden="true">
        N
      </div>
      <div className="chat-bubble chat-bubble-assistant chat-loading-bubble">
        <div className="loading-dots" aria-hidden="true">
          <span />
          <span />
          <span />
        </div>
        <span className="loading-text">Reviewing your request...</span>
      </div>
    </div>
  );
}
