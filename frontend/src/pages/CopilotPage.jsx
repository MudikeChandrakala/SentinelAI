import { useEffect, useRef, useState } from "react";

import apiClient from "../services/apiClient.js";

const SUGGESTED_PROMPTS = [
  "What's the current risk in Zone 3?",
  "Summarize today's active alerts",
  "Which zone needs attention right now?",
  "Any critical incidents open?",
];

/**
 * Copilot page — natural-language chat interface over live plant state.
 * Every question is sent to `POST /api/copilot/chat`, which runs
 * SentinelGraph and asks Gemini to explain the resulting structured
 * output. No history is persisted server-side — this component's state
 * is the only record, for this session only.
 */
function CopilotPage() {
  const [messages, setMessages] = useState([
    {
      role: "assistant",
      text: "Hi, I'm the SentinelAI Copilot. Ask me about current plant safety conditions — I'll run the live risk pipeline before answering.",
    },
  ]);
  const [draft, setDraft] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);

  const scrollRef = useRef(null);

  useEffect(() => {
    scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: "smooth" });
  }, [messages, isLoading, error]);

  const sendMessage = async (text) => {
    const trimmed = text.trim();
    if (!trimmed || isLoading) return;

    setMessages((prev) => [...prev, { role: "user", text: trimmed }]);
    setDraft("");
    setError(null);
    setIsLoading(true);

    try {
      const { data } = await apiClient.post("/copilot/chat", { message: trimmed });
      setMessages((prev) => [...prev, { role: "assistant", text: data.response }]);
    } catch (err) {
      setError(err.message || "The copilot couldn't respond. Please try again.");
    } finally {
      setIsLoading(false);
    }
  };

  const handleSubmit = (event) => {
    event.preventDefault();
    sendMessage(draft);
  };

  return (
    <div className="flex h-full flex-col gap-4">
      <div className="flex flex-wrap gap-2">
        {SUGGESTED_PROMPTS.map((prompt) => (
          <button
            key={prompt}
            type="button"
            onClick={() => sendMessage(prompt)}
            disabled={isLoading}
            className="rounded-full border border-sentinel-border bg-sentinel-panel px-3 py-1.5 text-xs font-medium text-sentinel-muted transition-colors hover:border-sentinel-accent hover:text-sentinel-accent disabled:opacity-50"
          >
            {prompt}
          </button>
        ))}
      </div>

      <div className="flex flex-1 flex-col overflow-hidden rounded-xl border border-sentinel-border bg-sentinel-panel">
        <div ref={scrollRef} className="flex-1 space-y-3 overflow-y-auto p-4">
          {messages.map((message, index) => (
            <div key={index} className={`flex ${message.role === "user" ? "justify-end" : "justify-start"}`}>
              <div
                className={[
                  "max-w-[75%] whitespace-pre-wrap rounded-lg px-4 py-2 text-sm leading-relaxed",
                  message.role === "user"
                    ? "bg-sentinel-accent/20 text-sentinel-text"
                    : "bg-sentinel-bg text-sentinel-text",
                ].join(" ")}
              >
                {message.text}
              </div>
            </div>
          ))}

          {isLoading && (
            <div className="flex justify-start">
              <div className="flex items-center gap-1 rounded-lg bg-sentinel-bg px-4 py-3">
                <span className="h-1.5 w-1.5 animate-bounce rounded-full bg-sentinel-muted [animation-delay:-0.3s]" />
                <span className="h-1.5 w-1.5 animate-bounce rounded-full bg-sentinel-muted [animation-delay:-0.15s]" />
                <span className="h-1.5 w-1.5 animate-bounce rounded-full bg-sentinel-muted" />
              </div>
            </div>
          )}

          {error && (
            <div className="flex justify-start">
              <div className="max-w-[75%] rounded-lg border border-sentinel-danger/30 bg-sentinel-danger/10 px-4 py-2 text-sm text-sentinel-danger">
                {error}
              </div>
            </div>
          )}
        </div>

        <form onSubmit={handleSubmit} className="flex items-center gap-2 border-t border-sentinel-border p-3">
          <input
            type="text"
            value={draft}
            onChange={(event) => setDraft(event.target.value)}
            placeholder="Ask the copilot..."
            disabled={isLoading}
            className="flex-1 rounded-lg border border-sentinel-border bg-sentinel-bg px-3 py-2 text-sm text-sentinel-text placeholder:text-sentinel-muted focus:border-sentinel-accent focus:outline-none disabled:opacity-50"
          />
          <button
            type="submit"
            disabled={isLoading || !draft.trim()}
            className="rounded-lg bg-sentinel-accent px-4 py-2 text-sm font-medium text-sentinel-bg transition-opacity hover:opacity-90 disabled:opacity-50"
          >
            Send
          </button>
        </form>
      </div>
    </div>
  );
}

export default CopilotPage;
