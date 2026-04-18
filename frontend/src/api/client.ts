import axios from "axios";
import { useChatStore, type Product } from "@/store/chatStore";

const client = () =>
  axios.create({
    baseURL: useChatStore.getState().apiBaseUrl,
    timeout: 60000,
  });

export interface ChatResponse {
  session_id: string;
  response: string;
  products: Product[];
  timestamp: string;
}

export interface VoiceResponse {
  transcript: string;
  response: string;
  products: Product[];
  audio_base64: string;
}

export interface HistoryResponse {
  history: { role: "user" | "assistant"; content: string }[];
}

export async function checkHealth(): Promise<boolean> {
  try {
    const { data } = await client().get("/health");
    return data?.status === "ok";
  } catch {
    return false;
  }
}

export async function sendChat(
  session_id: string,
  message: string,
): Promise<ChatResponse> {
  const { data } = await client().post<ChatResponse>("/chat/", {
    session_id,
    message,
  });
  return data;
}

export async function sendVoice(
  session_id: string,
  audio: Blob,
): Promise<VoiceResponse> {
  const fd = new FormData();
  fd.append("audio", audio, "recording.webm");
  fd.append("session_id", session_id);
  const { data } = await client().post<VoiceResponse>("/voice/", fd, {
    headers: { "Content-Type": "multipart/form-data" },
  });
  return data;
}

export async function getHistory(session_id: string): Promise<HistoryResponse> {
  const { data } = await client().get<HistoryResponse>(
    `/chat/history/${session_id}`,
  );
  return data;
}
