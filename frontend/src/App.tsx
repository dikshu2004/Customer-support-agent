import { useEffect, useState } from "react";
import { Navbar, type AppRoute } from "./components/Navbar";
import { Home } from "./pages/Home";
import { Support } from "./pages/Support";
import {
  createSupportRequest,
  sendSupportFollowUp,
  SupportApiError,
} from "./services/supportApi";
import type { ChatMessageItem, SupportStatus } from "./types/support";
import "./App.css";

function formatTime(date: Date): string {
  return date.toLocaleTimeString([], {
    hour: "numeric",
    minute: "2-digit",
  });
}

function createWelcomeMessage(): ChatMessageItem {
  return {
    id: "welcome-message",
    role: "assistant",
    content:
      "Welcome to North Electronics Support. Ask me about your order, returns, shipping, or payment options.",
    timestamp: formatTime(new Date()),
  };
}

function getRouteFromHash(): AppRoute {
  const hash = window.location.hash.toLowerCase();
  if (hash === "#/home" || hash === "#home") {
    return "home";
  }
  if (hash === "#/shop" || hash === "#shop") {
    return "shop";
  }
  return "support";
}

function setHashForRoute(route: AppRoute) {
  const targetHash =
    route === "home" ? "#/home" : route === "shop" ? "#/shop" : "#/support";
  if (window.location.hash !== targetHash) {
    window.location.hash = targetHash;
  }
}

export function App() {
  const [route, setRoute] = useState<AppRoute>(() => getRouteFromHash());

  const [messages, setMessages] = useState<ChatMessageItem[]>(() => [
    createWelcomeMessage(),
  ]);
  const [requestId, setRequestId] = useState<string | null>(null);
  const [status, setStatus] = useState<SupportStatus | null>(null);
  const [draft, setDraft] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [failedMessage, setFailedMessage] = useState<string | null>(null);

  useEffect(() => {
    function handleHashChange() {
      setRoute(getRouteFromHash());
    }
    window.addEventListener("hashchange", handleHashChange);
    return () => window.removeEventListener("hashchange", handleHashChange);
  }, []);

  useEffect(() => {
    if (route === "shop") {
      window.requestAnimationFrame(() => {
        const shopEl = document.getElementById("shop");
        shopEl?.scrollIntoView({ behavior: "smooth", block: "start" });
      });
    } else {
      window.scrollTo({ top: 0, behavior: "smooth" });
    }
  }, [route]);

  function navigate(nextRoute: AppRoute, prefillMessage?: string) {
    if (prefillMessage) {
      setDraft(prefillMessage);
    }
    setHashForRoute(nextRoute);
    setRoute(nextRoute);
  }

  async function dispatchMessage(messageText: string, isRetry = false) {
    const trimmed = messageText.trim();
    if (!trimmed || loading) {
      return;
    }

    setError(null);
    setFailedMessage(null);

    if (!isRetry) {
      const customerMessage: ChatMessageItem = {
        id: `customer-${Date.now()}-${Math.random().toString(36).slice(2, 7)}`,
        role: "customer",
        content: trimmed,
        timestamp: formatTime(new Date()),
      };
      setMessages((prev) => [...prev, customerMessage]);
      setDraft("");
    }

    setLoading(true);

    try {
      const data = requestId
        ? await sendSupportFollowUp(requestId, trimmed)
        : await createSupportRequest(trimmed);

      setRequestId(data.request_id);
      setStatus(data.status);

      const assistantMessage: ChatMessageItem = {
        id: `assistant-${Date.now()}-${Math.random().toString(36).slice(2, 7)}`,
        role: "assistant",
        content: data.reply,
        timestamp: formatTime(new Date()),
        status: data.status,
        sources: data.sources ?? [],
      };

      setMessages((prev) => [...prev, assistantMessage]);
    } catch (err) {
      const message =
        err instanceof SupportApiError
          ? err.message
          : "Something went wrong while contacting support. Please try again.";
      setError(message);
      setFailedMessage(trimmed);
    } finally {
      setLoading(false);
    }
  }

  function handleRetryLast() {
    if (!failedMessage || loading) {
      return;
    }
    void dispatchMessage(failedMessage, true);
  }

  function handleNewRequest() {
    if (loading) {
      return;
    }
    setRequestId(null);
    setStatus(null);
    setError(null);
    setFailedMessage(null);
    setDraft("");
    setMessages([createWelcomeMessage()]);
  }

  return (
    <div className="app-shell">
      <Navbar
        activeRoute={route}
        onNavigate={(next) => navigate(next)}
        hasActiveSupportSession={Boolean(requestId)}
      />

      <main className="app-main">
        {route === "support" ? (
          <Support
            messages={messages}
            requestId={requestId}
            status={status}
            draft={draft}
            loading={loading}
            error={error}
            canRetry={Boolean(failedMessage)}
            onDraftChange={setDraft}
            onSendMessage={(text) => {
              void dispatchMessage(text, false);
            }}
            onRetryLast={handleRetryLast}
            onDismissError={() => {
              setError(null);
              setFailedMessage(null);
            }}
            onNewRequest={handleNewRequest}
          />
        ) : (
          <Home onOpenSupport={(prefill) => navigate("support", prefill)} />
        )}
      </main>

      <footer className="site-footer">
        <div className="container footer-inner">
          <div className="footer-brand-block">
            <span className="footer-brand-name">North Electronics Store</span>
            <div className="footer-contact" aria-label="Contact Us">
              <span className="footer-contact-label">Contact Us:</span>
              <a
                href="mailto:dikshasomwanshi24@gmail.com?subject=North%20Electronics%20Support"
                className="footer-email-link"
              >
                <svg
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="1.7"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  width="15"
                  height="15"
                  aria-hidden="true"
                >
                  <rect x="3" y="5" width="18" height="14" rx="2" />
                  <path d="M3 7l9 6 9-6" />
                </svg>
                <span>dikshasomwanshi24@gmail.com</span>
              </a>
            </div>
          </div>

          <div className="footer-links">
            <a
              href="#/support"
              onClick={(event) => {
                event.preventDefault();
                navigate("support");
              }}
            >
              Customer Support
            </a>
            <a
              href="#/home"
              onClick={(event) => {
                event.preventDefault();
                navigate("home");
              }}
            >
              Home
            </a>
            <a
              href="#/shop"
              onClick={(event) => {
                event.preventDefault();
                navigate("shop");
              }}
            >
              Shop
            </a>
            <a href="mailto:dikshasomwanshi24@gmail.com?subject=North%20Electronics%20Support">
              Contact Us
            </a>
          </div>
        </div>
      </footer>
    </div>
  );
}

export default App;
