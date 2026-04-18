import { create } from "zustand";
import { persist } from "zustand/middleware";

export interface Product {
  name: string;
  price: number;
  original_price?: number;
  discount_percent?: number;
  rating?: number;
  reviews_count?: number;
  product_url: string;
  image_url: string;
  source: string;
}

export interface Message {
  id: string;
  role: "user" | "assistant";
  content: string;
  products?: Product[];
  timestamp: string;
}

export interface Session {
  id: string;
  title: string;
  createdAt: string;
}

interface ChatState {
  apiBaseUrl: string;
  sessionId: string;
  sessions: Session[];
  messages: Message[];
  isLoading: boolean;
  isRecording: boolean;
  isBackendOnline: boolean | null;
  setApiBaseUrl: (url: string) => void;
  setBackendOnline: (online: boolean) => void;
  setLoading: (v: boolean) => void;
  setRecording: (v: boolean) => void;
  addMessage: (m: Message) => void;
  setMessages: (m: Message[]) => void;
  newSession: () => void;
  switchSession: (id: string) => void;
  ensureSessionTitle: (firstUserMessage: string) => void;
}

const uuid = () =>
  (crypto && "randomUUID" in crypto
    ? crypto.randomUUID()
    : Math.random().toString(36).slice(2) + Date.now().toString(36));

export const useChatStore = create<ChatState>()(
  persist(
    (set, get) => ({
      apiBaseUrl: "http://localhost:8000",
      sessionId: uuid(),
      sessions: [],
      messages: [],
      isLoading: false,
      isRecording: false,
      isBackendOnline: null,
      setApiBaseUrl: (url) => set({ apiBaseUrl: url.replace(/\/$/, "") }),
      setBackendOnline: (online) => set({ isBackendOnline: online }),
      setLoading: (v) => set({ isLoading: v }),
      setRecording: (v) => set({ isRecording: v }),
      addMessage: (m) => set({ messages: [...get().messages, m] }),
      setMessages: (m) => set({ messages: m }),
      newSession: () => {
        const id = uuid();
        const session: Session = {
          id,
          title: "New chat",
          createdAt: new Date().toISOString(),
        };
        set({
          sessionId: id,
          sessions: [session, ...get().sessions],
          messages: [],
        });
      },
      switchSession: (id) => {
        set({ sessionId: id, messages: [] });
      },
      ensureSessionTitle: (firstUserMessage) => {
        const { sessions, sessionId } = get();
        const exists = sessions.find((s) => s.id === sessionId);
        const title =
          firstUserMessage.length > 40
            ? firstUserMessage.slice(0, 40) + "…"
            : firstUserMessage;
        if (!exists) {
          set({
            sessions: [
              { id: sessionId, title, createdAt: new Date().toISOString() },
              ...sessions,
            ],
          });
        } else if (exists.title === "New chat") {
          set({
            sessions: sessions.map((s) =>
              s.id === sessionId ? { ...s, title } : s,
            ),
          });
        }
      },
    }),
    {
      name: "shopping-agent-store",
      partialize: (s) => ({
        apiBaseUrl: s.apiBaseUrl,
        sessionId: s.sessionId,
        sessions: s.sessions,
      }),
    },
  ),
);
