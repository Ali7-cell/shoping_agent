import { useState, type FormEvent, type KeyboardEvent } from "react";
import { Send, Loader2 } from "lucide-react";
import { toast } from "sonner";
import { useChatStore, type Message } from "@/store/chatStore";
import { sendChat } from "@/api/client";
import { VoiceButton } from "./VoiceButton";

const uuid = () =>
  (crypto && "randomUUID" in crypto
    ? crypto.randomUUID()
    : Math.random().toString(36).slice(2));

export function InputBar() {
  const [text, setText] = useState("");
  const { sessionId, isLoading, isRecording, addMessage, setLoading, ensureSessionTitle } =
    useChatStore();

  const submit = async (e?: FormEvent) => {
    e?.preventDefault();
    const message = text.trim();
    if (!message || isLoading) return;
    setText("");

    const userMsg: Message = {
      id: uuid(),
      role: "user",
      content: message,
      timestamp: new Date().toISOString(),
    };
    addMessage(userMsg);
    ensureSessionTitle(message);
    setLoading(true);

    try {
      const data = await sendChat(sessionId, message);
      addMessage({
        id: uuid(),
        role: "assistant",
        content: data.response,
        products: data.products,
        timestamp: data.timestamp || new Date().toISOString(),
      });
    } catch (err: any) {
      console.error(err);
      toast.error(
        err?.response?.data?.detail ||
          err?.message ||
          "Failed to reach the agent",
      );
    } finally {
      setLoading(false);
    }
  };

  const onKey = (e: KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      submit();
    }
  };

  return (
    <form
      onSubmit={submit}
      className="flex items-end gap-2 border-t border-border bg-card/60 px-3 py-3 backdrop-blur-md sm:px-6"
    >
      <div className="flex-1 rounded-2xl border border-border bg-background/60 px-3 py-2 transition-smooth focus-within:border-primary/70 focus-within:shadow-[0_0_0_3px_oklch(0.82_0.16_200/0.15)]">
        <textarea
          rows={1}
          value={text}
          onChange={(e) => {
            setText(e.target.value);
            e.currentTarget.style.height = "auto";
            e.currentTarget.style.height =
              Math.min(e.currentTarget.scrollHeight, 140) + "px";
          }}
          onKeyDown={onKey}
          placeholder={
            isRecording
              ? "Listening…"
              : "Ask for products, deals, comparisons…"
          }
          disabled={isLoading || isRecording}
          className="max-h-36 w-full resize-none bg-transparent text-sm text-foreground outline-none placeholder:text-muted-foreground disabled:opacity-60"
        />
      </div>

      <VoiceButton />

      <button
        type="submit"
        disabled={isLoading || isRecording || !text.trim()}
        className="flex h-11 w-11 shrink-0 items-center justify-center rounded-full bg-gradient-to-br from-primary to-primary-glow text-primary-foreground shadow-[var(--shadow-glow)] transition-smooth hover:scale-105 disabled:cursor-not-allowed disabled:opacity-40 disabled:hover:scale-100"
        aria-label="Send"
      >
        {isLoading ? (
          <Loader2 className="h-5 w-5 animate-spin" />
        ) : (
          <Send className="h-4 w-4" />
        )}
      </button>
    </form>
  );
}
