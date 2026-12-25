// Microphone -> 16 kHz, 16-bit mono in pieces of 50 ms, as Gemini Live wants it.
// shortcut: averages samples down and cannot raise the rate; a microphone below 16 kHz would sound too fast
class Mic extends AudioWorkletProcessor {
  constructor() { super(); this.step = sampleRate / 16000; this.pos = this.sum = this.n = this.len = 0; this.out = new Int16Array(800); }
  process([input]) {
    for (const v of input[0] ?? []) {
      this.sum += v; this.n++;
      if (++this.pos < this.step) continue;
      this.pos -= this.step;
      this.out[this.len++] = Math.max(-1, Math.min(1, this.sum / this.n)) * 32767;
      this.sum = this.n = 0;
      if (this.len === this.out.length) { this.port.postMessage(this.out.slice().buffer); this.len = 0; }
    }
    return true;
  }
}
registerProcessor("mic", Mic);
