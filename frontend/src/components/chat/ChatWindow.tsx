import { useEffect, useRef } from "react";
import { Sparkles, Loader2 } from "lucide-react";
import { useChatStore } from "@/store/chatStore";
import { MessageBubble } from "./MessageBubble";

const SUGGESTIONS = [
  "Show me wireless earbuds under Rs 5000",
  "Best gaming mouse on Daraz",
  "Compare iPhone 15 vs Samsung S24",
  "Deals on winter jackets for men",
];

export function ChatWindow() {
  const { messages, isLoading, addMessage, sessionId, ensureSessionTitle } =
    useChatStore();
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isLoading]);

  const trySuggestion = async (s: string) => {
    const { sendChat } = await import("@/api/client");
    const { toast } = await import("sonner");
    const uuid = () =>
      crypto && "randomUUID" in crypto
        ? crypto.randomUUID()
        : Math.random().toString(36).slice(2);

    addMessage({
      id: uuid(),
      role: "user",
      content: s,
      timestamp: new Date().toISOString(),
    });
    ensureSessionTitle(s);
    useChatStore.getState().setLoading(true);
    try {
      const data = await sendChat(sessionId, s);
      addMessage({
        id: uuid(),
        role: "assistant",
        content: data.response,
        products: data.products,
        timestamp: data.timestamp,
      });
    } catch (err: any) {
      toast.error(err?.message || "Request failed");
    } finally {
      useChatStore.getState().setLoading(false);
    }
  };

  return (
    <div className="flex-1 overflow-y-auto px-3 py-6 sm:px-6">
      {messages.length === 0 ? (
        <div className="mx-auto flex h-full max-w-2xl flex-col items-center justify-center gap-6 text-center">
          <div className="relative">
            <div
              className="absolute inset-0 -z-10 blur-3xl"
              style={{ background: "var(--gradient-glow)" }}
            />
            <div className="flex h-16 w-16 items-center justify-center rounded-2xl bg-gradient-to-br from-primary to-primary-glow shadow-[var(--shadow-glow)] animate-glow-pulse">
              <Sparkles className="h-8 w-8 text-primary-foreground" />
            </div>
          </div>
          <div>
            <h2 className="text-3xl font-bold tracking-tight text-foreground">
              Your AI Shopping Agent
            </h2>
            <p className="mt-2 text-sm text-muted-foreground">
              Ask about prices, deals, comparisons across Pakistan's biggest
              stores.
            </p>
          </div>
          <div className="grid w-full grid-cols-1 gap-2 sm:grid-cols-2">
            {SUGGESTIONS.map((s) => (
              <button
                key={s}
                onClick={() => trySuggestion(s)}
                className="rounded-xl border border-border bg-card/60 px-4 py-3 text-left text-sm text-foreground transition-smooth hover:border-primary/60 hover:bg-card"
              >
                {s}
              </button>
            ))}
          </div>
        </div>
      ) : (
        <div className="mx-auto flex max-w-4xl flex-col gap-5">
          {messages.map((m) => (
            <MessageBubble key={m.id} message={m} />
          ))}
          {isLoading && (
            <div className="flex items-center gap-2 text-sm text-muted-foreground animate-fade-up">
              <Loader2 className="h-4 w-4 animate-spin text-primary" />
              Agent is thinking…
            </div>
          )}
          <div ref={bottomRef} />
        </div>
      )}
    </div>
  );
}
