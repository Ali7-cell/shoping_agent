import { Plus, MessageSquare, Settings, X } from "lucide-react";
import { useState } from "react";
import { useChatStore } from "@/store/chatStore";
import { toast } from "sonner";
import { checkHealth } from "@/api/client";

interface Props {
  open: boolean;
  onClose: () => void;
}

export function Sidebar({ open, onClose }: Props) {
  const {
    sessions,
    sessionId,
    newSession,
    switchSession,
    apiBaseUrl,
    setApiBaseUrl,
    setBackendOnline,
  } = useChatStore();
  const [showSettings, setShowSettings] = useState(false);
  const [draftUrl, setDraftUrl] = useState(apiBaseUrl);
  const [testing, setTesting] = useState(false);

  const saveUrl = async () => {
    setApiBaseUrl(draftUrl);
    setTesting(true);
    const ok = await checkHealth();
    setBackendOnline(ok);
    setTesting(false);
    ok ? toast.success("Backend online") : toast.error("Backend unreachable");
  };

  return (
    <>
      {open && (
        <div
          onClick={onClose}
          className="fixed inset-0 z-30 bg-black/60 backdrop-blur-sm md:hidden"
        />
      )}
      <aside
        className={`fixed inset-y-0 left-0 z-40 flex w-72 flex-col border-r border-sidebar-border bg-sidebar text-sidebar-foreground transition-transform duration-300 md:static md:translate-x-0 ${
          open ? "translate-x-0" : "-translate-x-full"
        }`}
      >
        <div className="flex items-center justify-between p-4">
          <div className="flex items-center gap-2">
            <div className="h-8 w-8 rounded-lg bg-gradient-to-br from-primary to-primary-glow shadow-[var(--shadow-glow)]" />
            <div>
              <p className="text-sm font-bold">ShopAgent PK</p>
              <p className="text-[10px] text-muted-foreground">AI commerce</p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="rounded-md p-1 text-muted-foreground hover:bg-sidebar-accent md:hidden"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        <button
          onClick={() => {
            newSession();
            onClose();
          }}
          className="mx-3 flex items-center justify-center gap-2 rounded-xl border border-primary/40 bg-primary/10 py-2.5 text-sm font-medium text-primary transition-smooth hover:bg-primary/20"
        >
          <Plus className="h-4 w-4" /> New chat
        </button>

        <div className="mt-4 flex-1 overflow-y-auto px-2 pb-4">
          <p className="px-2 pb-2 text-[10px] font-semibold uppercase tracking-wider text-muted-foreground">
            History
          </p>
          {sessions.length === 0 && (
            <p className="px-2 text-xs text-muted-foreground">
              No previous sessions yet.
            </p>
          )}
          <ul className="space-y-1">
            {sessions.map((s) => (
              <li key={s.id}>
                <button
                  onClick={() => {
                    switchSession(s.id);
                    onClose();
                  }}
                  className={`flex w-full items-center gap-2 truncate rounded-lg px-2 py-2 text-left text-sm transition-smooth hover:bg-sidebar-accent ${
                    s.id === sessionId
                      ? "bg-sidebar-accent text-sidebar-accent-foreground"
                      : "text-muted-foreground"
                  }`}
                >
                  <MessageSquare className="h-3.5 w-3.5 shrink-0" />
                  <span className="truncate">{s.title}</span>
                </button>
              </li>
            ))}
          </ul>
        </div>

        <div className="border-t border-sidebar-border p-3">
          <button
            onClick={() => setShowSettings((v) => !v)}
            className="flex w-full items-center gap-2 rounded-lg px-2 py-2 text-sm text-muted-foreground transition-smooth hover:bg-sidebar-accent"
          >
            <Settings className="h-4 w-4" /> Backend settings
          </button>
          {showSettings && (
            <div className="mt-2 space-y-2 rounded-lg bg-sidebar-accent/50 p-3">
              <label className="block text-[10px] font-semibold uppercase tracking-wider text-muted-foreground">
                API base URL
              </label>
              <input
                value={draftUrl}
                onChange={(e) => setDraftUrl(e.target.value)}
                placeholder="http://localhost:8000"
                className="w-full rounded-md border border-border bg-background px-2 py-1.5 text-xs text-foreground outline-none focus:border-primary"
              />
              <button
                onClick={saveUrl}
                disabled={testing}
                className="w-full rounded-md bg-primary py-1.5 text-xs font-medium text-primary-foreground hover:opacity-90 disabled:opacity-50"
              >
                {testing ? "Testing…" : "Save & test"}
              </button>
              <p className="text-[10px] leading-snug text-muted-foreground">
                Use a public tunnel (ngrok/Cloudflare) for the cloud preview.
              </p>
            </div>
          )}
        </div>
      </aside>
    </>
  );
}
