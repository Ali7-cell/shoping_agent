import { useRef, useCallback } from "react";
import { toast } from "sonner";
import { sendVoice } from "@/api/client";
import { useChatStore, type Message } from "@/store/chatStore";

const uuid = () =>
  (crypto && "randomUUID" in crypto
    ? crypto.randomUUID()
    : Math.random().toString(36).slice(2));

export function useVoice() {
  const recorderRef = useRef<MediaRecorder | null>(null);
  const chunksRef = useRef<BlobPart[]>([]);
  const streamRef = useRef<MediaStream | null>(null);

  const start = useCallback(async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      streamRef.current = stream;
      const mr = new MediaRecorder(stream, { mimeType: "audio/webm" });
      chunksRef.current = [];
      mr.ondataavailable = (e) => {
        if (e.data.size > 0) chunksRef.current.push(e.data);
      };
      mr.start();
      recorderRef.current = mr;
      useChatStore.getState().setRecording(true);
    } catch (err) {
      console.error(err);
      toast.error("Microphone access denied");
    }
  }, []);

  const stop = useCallback(async () => {
    const mr = recorderRef.current;
    if (!mr) return;
    const store = useChatStore.getState();

    await new Promise<void>((resolve) => {
      mr.onstop = () => resolve();
      mr.stop();
    });
    streamRef.current?.getTracks().forEach((t) => t.stop());
    store.setRecording(false);

    const blob = new Blob(chunksRef.current, { type: "audio/webm" });
    if (blob.size < 500) {
      toast.error("Recording too short");
      return;
    }

    store.setLoading(true);
    try {
      const data = await sendVoice(store.sessionId, blob);
      const userMsg: Message = {
        id: uuid(),
        role: "user",
        content: data.transcript || "🎤 (voice message)",
        timestamp: new Date().toISOString(),
      };
      const aiMsg: Message = {
        id: uuid(),
        role: "assistant",
        content: data.response,
        products: data.products,
        timestamp: new Date().toISOString(),
      };
      store.addMessage(userMsg);
      store.addMessage(aiMsg);
      store.ensureSessionTitle(data.transcript || "Voice chat");

      if (data.audio_base64) {
        try {
          const bin = atob(data.audio_base64);
          const bytes = new Uint8Array(bin.length);
          for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
          const audioBlob = new Blob([bytes], { type: "audio/mpeg" });
          const url = URL.createObjectURL(audioBlob);
          const audio = new Audio(url);
          audio.play().catch(() => {});
        } catch (e) {
          console.warn("Audio playback failed", e);
        }
      }
    } catch (err: any) {
      console.error(err);
      toast.error(err?.message || "Voice request failed");
    } finally {
      store.setLoading(false);
    }
  }, []);

  return { start, stop };
}
