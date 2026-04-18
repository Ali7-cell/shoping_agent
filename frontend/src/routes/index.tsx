import { createFileRoute } from "@tanstack/react-router";
import { useEffect, useState } from "react";
import { Toaster } from "@/components/ui/sonner";
import { Header } from "@/components/chat/Header";
import { Sidebar } from "@/components/chat/Sidebar";
import { ChatWindow } from "@/components/chat/ChatWindow";
import { InputBar } from "@/components/chat/InputBar";
import { useChatStore } from "@/store/chatStore";
import { checkHealth } from "@/api/client";

export const Route = createFileRoute("/")({
  component: Index,
  head: () => ({
    meta: [
      { title: "ShopAgent PK — AI Shopping Agent for Pakistan" },
      {
        name: "description",
        content:
          "Conversational AI that finds the best deals on Daraz and across Pakistan. Voice & text shopping assistant.",
      },
    ],
  }),
});

function Index() {
  const [open, setOpen] = useState(false);
  const apiBaseUrl = useChatStore((s) => s.apiBaseUrl);
  const setBackendOnline = useChatStore((s) => s.setBackendOnline);

  useEffect(() => {
    let cancelled = false;
    (async () => {
      const ok = await checkHealth();
      if (!cancelled) setBackendOnline(ok);
    })();
    return () => {
      cancelled = true;
    };
  }, [apiBaseUrl, setBackendOnline]);

  return (
    <div
      className="flex h-screen w-full overflow-hidden text-foreground"
      style={{ background: "var(--gradient-surface)" }}
    >
      <Sidebar open={open} onClose={() => setOpen(false)} />
      <div className="relative flex min-w-0 flex-1 flex-col">
        <div
          className="pointer-events-none absolute inset-x-0 top-0 h-[40vh] -z-0"
          style={{ background: "var(--gradient-glow)" }}
        />
        <div className="relative z-10 flex h-full flex-col">
          <Header onMenu={() => setOpen(true)} />
          <ChatWindow />
          <InputBar />
        </div>
      </div>
      <Toaster />
    </div>
  );
}
