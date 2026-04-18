import { Mic } from "lucide-react";
import { useVoice } from "@/hooks/useVoice";
import { useChatStore } from "@/store/chatStore";

export function VoiceButton() {
  const { start, stop } = useVoice();
  const { isRecording, isLoading } = useChatStore();

  const onDown = (e: React.PointerEvent) => {
    e.preventDefault();
    if (isLoading) return;
    start();
  };
  const onUp = (e: React.PointerEvent) => {
    e.preventDefault();
    if (isRecording) stop();
  };

  return (
    <button
      type="button"
      onPointerDown={onDown}
      onPointerUp={onUp}
      onPointerLeave={(e) => {
        if (isRecording) onUp(e);
      }}
      disabled={isLoading}
      aria-label="Hold to record"
      className={`flex h-11 w-11 shrink-0 items-center justify-center rounded-full border border-border bg-secondary text-foreground transition-smooth hover:border-primary/60 disabled:opacity-40 ${
        isRecording
          ? "bg-destructive text-destructive-foreground border-destructive animate-pulse-ring"
          : ""
      }`}
    >
      <Mic className="h-4 w-4" />
    </button>
  );
}
