// Voice chat with the guide: microphone up, Gemini's voice down, and the sections it wants to show. The pass comes from /api/guide.
import { useCallback, useEffect, useRef, useState } from "react";

const SOCKET = "wss://generativelanguage.googleapis.com/ws/google.ai.generativelanguage.v1beta.GenerativeService.BidiGenerateContentConstrained";
const IDLE = 90_000; // nobody has said anything for this long: hang up
export type Talk = { state: "off" | "connecting" | "listening" | "speaking"; problem: string | null; start: () => void; stop: () => void };

type Message = {
  setupComplete?: object;
  serverContent?: { interrupted?: boolean; inputTranscription?: { text?: string }; modelTurn?: { parts?: Array<{ inlineData?: { data: string } }> } };
  toolCall?: { functionCalls?: Array<{ id: string; name: string; args?: { section?: string } }> };
};
interface Hooks { onState: (s: Talk["state"]) => void; onProblem: (text: string) => void; onShow: (section: string) => boolean }

const toBase64 = (b: ArrayBuffer) => { let s = ""; for (const x of new Uint8Array(b)) s += String.fromCharCode(x); return btoa(s); };
const PROBLEMS: Record<string, string> = {
  off: "The guide cannot talk yet. Please look around, or use the arrows.",
  busy: "The guide is talking with many visitors. Please try again later.",
  mic: "Please allow the microphone, so that the guide can hear you.",
  failed: "The guide could not be reached. Please try again.",
};

/** Starts a chat; must be called from a click, because browsers play sound only after one. Returns the function that ends it. */
function talk({ onState, onProblem, onShow }: Hooks) {
  const audio = new AudioContext(), playing = new Set<AudioBufferSourceNode>();
  let over = false, ready = false, leaving = false, next = 0, socket: WebSocket | undefined, mic: MediaStream | undefined, idle: ReturnType<typeof setTimeout> | undefined;

  const end = (problem?: string) => {
    if (over) return;
    over = true;
    clearTimeout(idle);
    socket?.close();
    mic?.getTracks().forEach((t) => t.stop());
    audio.close().catch(() => {});
    onState("off");
    if (problem) onProblem(PROBLEMS[problem] ?? PROBLEMS.failed);
  };
  const awake = () => { clearTimeout(idle); idle = setTimeout(() => end(), IDLE); };
  /** The voice has gone silent: listen again, or hang up if the guide has said goodbye. Its last words may still be on the way. */
  const leave = () => { onState("listening"); if (leaving) setTimeout(() => { if (!playing.size) end(); }, 1500); };
  const hush = () => { playing.forEach((s) => { s.onended = null; s.stop(); }); playing.clear(); next = 0; onState("listening"); };
  const say = (data: string) => {
    const raw = Uint8Array.from(atob(data), (c) => c.charCodeAt(0)), pcm = new DataView(raw.buffer), n = raw.length >> 1;
    if (!n) return;
    const buffer = audio.createBuffer(1, n, 24000), out = buffer.getChannelData(0), source = audio.createBufferSource();
    for (let i = 0; i < n; i++) out[i] = pcm.getInt16(i * 2, true) / 32768;
    source.buffer = buffer;
    source.connect(audio.destination);
    next = Math.max(next, audio.currentTime + 0.06);
    source.start(next);
    next += buffer.duration;
    playing.add(source);
    onState("speaking");
    source.onended = () => { if (over) return; playing.delete(source); awake(); if (!playing.size) leave(); };
  };

  /** Does what the model asks for. It has these two wishes only; anything else is refused. */
  const obey = (name: string, section = "") => {
    if (name === "end_chat") { leaving = true; setTimeout(() => end(), 12_000); if (!playing.size) leave(); return "The chat ends now."; }
    return name === "show_section" && onShow(section) ? "The visitor now sees this section." : "There is no such section.";
  };

  const run = async () => {
    await audio.resume();
    const heard = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: true, noiseSuppression: true, autoGainControl: true } }).catch(() => null);
    if (over) return heard?.getTracks().forEach((t) => t.stop());
    if (!heard) return end("mic");
    mic = heard;
    heard.getAudioTracks()[0].onended = () => end("mic"); // unplugged, or no longer allowed
    // only now: the pass must be used within 2 minutes, and the browser's question may stay open for longer
    const answer = await fetch("/api/guide", { method: "POST" }), { pass, model, error } = (await answer.json()) as { pass?: string; model?: string; error?: string };
    if (over) return;
    if (!pass) return end(error ?? "failed");
    await audio.audioWorklet.addModule("/guide/mic.js");
    if (over) return;
    const ears = new AudioWorkletNode(audio, "mic", { numberOfOutputs: 0 });
    audio.createMediaStreamSource(heard).connect(ears);

    const ws = (socket = new WebSocket(`${SOCKET}?access_token=${encodeURIComponent(pass)}`)), send = (m: object) => { if (ws.readyState === WebSocket.OPEN) ws.send(JSON.stringify(m)); };
    ws.binaryType = "arraybuffer";
    ws.onopen = () => send({ setup: { model } }); // the rest of the setup is locked into the pass
    ws.onclose = (e) => end(ready && e.code === 1000 ? undefined : "failed");
    // nothing is sent from a tab in the background; the idle timer then hangs up
    ears.port.onmessage = (e: MessageEvent<ArrayBuffer>) => { if (ready && !document.hidden) send({ realtimeInput: { audio: { data: toBase64(e.data), mimeType: "audio/pcm;rate=16000" } } }); };
    ws.onmessage = (e: MessageEvent<string | ArrayBuffer>) => {
      if (over) return;
      const { setupComplete, serverContent: said, toolCall } = JSON.parse(typeof e.data === "string" ? e.data : new TextDecoder().decode(e.data)) as Message;
      if (setupComplete) {
        ready = true; awake(); onState("listening");
        send({ realtimeInput: { text: "A visitor has just arrived. Welcome them now." } });
      }
      if (said?.interrupted) hush();
      if (said?.inputTranscription?.text) awake();
      for (const p of said?.modelTurn?.parts ?? []) if (p.inlineData) say(p.inlineData.data);
      if (toolCall) send({ toolResponse: { functionResponses: (toolCall.functionCalls ?? []).map(({ id, name, args }) => ({ id, name, response: { result: obey(name, args?.section) } })) } });
    };
  };
  onState("connecting");
  run().catch(() => end("failed"));
  return () => end();
}

/** onShow travels to a section and says whether it exists. */
export function useLiveGuide(onShow: (section: string) => boolean): Talk {
  const [state, setState] = useState<Talk["state"]>("off"), [problem, setProblem] = useState<string | null>(null);
  const hangUp = useRef<(() => void) | null>(null), show = useRef(onShow);
  useEffect(() => { show.current = onShow; }, [onShow]);
  const stop = useCallback(() => { hangUp.current?.(); hangUp.current = null; }, []);
  const start = useCallback(() => {
    stop();
    setProblem(null);
    hangUp.current = talk({ onState: setState, onProblem: setProblem, onShow: (s) => show.current(s) });
  }, [stop]);
  useEffect(() => stop, [stop]);
  return { state, problem, start, stop };
}
