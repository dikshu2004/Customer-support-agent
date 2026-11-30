
import { useState } from "react";
import type { FormEvent } from "react";
import "./App.css";

type SupportReply = {
  request_id: string;
  status: "answered" | "needs_information" | "human_support";
  reply: string;
  sources: string[];
};

function App() {
  const [question, setQuestion] = useState("");
  const [reply, setReply] = useState<SupportReply | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();

    if (!question.trim() || loading) {
      return;
    }

    setLoading(true);
    setError("");
    setReply(null);

    try {
      const response = await fetch(
        "http://127.0.0.1:8000/api/support-requests",
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            message: question,
          }),
        }
      );

      if (!response.ok) {
        throw new Error("Something went wrong. Please try again.");
      }

      const data: SupportReply = await response.json();

      setReply(data);
      setQuestion("");
    } catch (error) {
      setError(
        error instanceof Error
          ? error.message
          : "Unable to connect to the server."
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <main>
      <header>
        <h1>North Electronics Store</h1>
        <p>Customer Support</p>
      </header>

      <section>
        <h2>How can we help?</h2>
        <p>Ask us about an order, a return, or our store policies.</p>

        <form onSubmit={handleSubmit}>
          <label htmlFor="question">Your message</label>

          <textarea
            id="question"
            value={question}
            onChange={(event) => setQuestion(event.target.value)}
            placeholder="For example: Can I return my headphones?"
            required
          />

          <button type="submit" disabled={loading}>
            {loading ? "Sending..." : "Send request"}
          </button>
        </form>

        {error && (
          <p role="alert">{error}</p>
        )}

        {reply && (
          <section aria-live="polite">
            <h2>Support reply</h2>

            <p>
              <strong>Request ID:</strong> {reply.request_id}
            </p>

            <p>
              <strong>Status:</strong> {reply.status}
            </p>

            <p>{reply.reply}</p>
          </section>
        )}
      </section>
    </main>
  );
}

export default App;
