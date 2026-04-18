import { Menu } from "lucide-react";
import { useChatStore } from "@/store/chatStore";

export function Header({ onMenu }: { onMenu: () => void }) {
  const isOnline = useChatStore((s) => s.isBackendOnline);

  const status =
    isOnline === null
      ? { color: "bg-muted-foreground", label: "Checking…" }
      : isOnline
        ? { color: "bg-success animate-glow-pulse", label: "Backend online" }
        : { color: "bg-destructive", label: "Backend offline" };

  return (
    <header className="flex items-center justify-between border-b border-border bg-card/40 px-3 py-3 backdrop-blur-md sm:px-6">
      <div className="flex items-center gap-3">
        <button
          onClick={onMenu}
          className="rounded-md p-2 text-muted-foreground hover:bg-secondary md:hidden"
          aria-label="Open menu"
        >
          <Menu className="h-5 w-5" />
        </button>
        <div>
          <h1 className="text-sm font-bold tracking-tight text-foreground sm:text-base">
            AI Shopping Agent
          </h1>
          <p className="text-[10px] text-muted-foreground">
            Pakistan · Daraz & more
          </p>
        </div>
      </div>

      <div className="flex items-center gap-2 rounded-full border border-border bg-background/60 px-3 py-1.5">
        <span className={`h-2 w-2 rounded-full ${status.color}`} />
        <span className="text-[11px] font-medium text-muted-foreground">
          {status.label}
        </span>
      </div>
    </header>
  );
}
