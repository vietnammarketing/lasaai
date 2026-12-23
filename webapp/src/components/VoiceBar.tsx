import { useEffect, useRef } from 'react';
import './VoiceBar.css';

type Props = {
  cancel: () => void;
  finish: (send: boolean) => void;
  pending: boolean;
};

export function VoiceBar({ cancel, finish, pending }: Props) {
  const ref = useRef<HTMLCanvasElement>(null);
  useEffect(() => {
    if (pending || !ref.current) return;
    const canvas = ref.current;
    const pen = canvas.getContext('2d');
    if (!pen) return;
    let disposed = false;
    let stream: MediaStream | undefined;
    let context: AudioContext | undefined;
    let frame = 0;
    const levels: number[] = [];
    let last = 0;
    async function listen() {
      // Only amplitude is sampled here. SpeechRecognition handles transcription.
      context = new AudioContext();
      await context.resume();
      if (disposed) return;
      stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      if (disposed) {
        stream.getTracks().forEach(track => track.stop());
        return;
      }
      const analyser = context.createAnalyser();
      analyser.fftSize = 1024;
      context.createMediaStreamSource(stream).connect(analyser);
      const samples = new Float32Array(analyser.fftSize);
      function draw(now: number) {
        if (disposed) return;
        frame = requestAnimationFrame(draw);
        if (now - last < 42) return;
        last = now;
        analyser.getFloatTimeDomainData(samples);
        let energy = 0;
        for (const sample of samples) energy += sample * sample;
        const amplitude = Math.sqrt(energy / samples.length);
        const width = canvas.clientWidth;
        const count = Math.floor(width / 5);
        levels.push(Math.min(1, Math.sqrt(Math.max(0, amplitude - .004) * 6)));
        if (levels.length > count) levels.splice(0, levels.length - count);
        const scale = window.devicePixelRatio || 1;
        if (canvas.width !== Math.round(width * scale)) canvas.width = Math.round(width * scale);
        canvas.height = Math.round(36 * scale);
        pen!.setTransform(scale, 0, 0, scale, 0, 0);
        pen!.lineWidth = 2;
        pen!.lineCap = 'round';
        for (let i = 0; i < count; i++) {
          const height = (levels[levels.length - 1 - i] || 0) * 14 + .05;
          const x = width - 3 - i * 5;
          pen!.strokeStyle = height > .1 ? '#909090' : '#cacaca';
          pen!.beginPath();
          pen!.moveTo(x, 18 - height);
          pen!.lineTo(x, 18 + height);
          pen!.stroke();
        }
      }
      frame = requestAnimationFrame(draw);
    }
    const release = () => {
      disposed = true;
      cancelAnimationFrame(frame);
      stream?.getTracks().forEach(track => track.stop());
      if (context && context.state !== 'closed') void context.close().catch(() => {});
    };
    listen().catch(release);
    return release;
  }, [pending]);

  return <div className="voice-bar" role="group" aria-label="Nhập bằng giọng nói">
    <button type="button" title="Hủy thu âm" aria-label="Hủy thu âm" onClick={cancel}>
      <svg width="20" height="20" viewBox="0 0 20 20" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round"><path d="M5 5L15 15M15 5L5 15"/></svg>
    </button>
    {pending ? <span role="status">Đang nhận dạng…</span> : <canvas ref={ref} aria-label="Đang nghe tiếng Việt" />}
    <button type="button" title="Dừng và xem văn bản" aria-label="Dừng và xem văn bản" disabled={pending} onClick={() => finish(false)}>
      <svg width="14" height="14" viewBox="0 0 14 14"><rect x="1" y="1" width="12" height="12" rx="3" fill="currentColor"/></svg>
    </button>
    <button type="button" className="voice-send" title="Dừng và gửi" aria-label="Dừng và gửi" disabled={pending} onClick={() => finish(true)}>
      <svg width="20" height="20" viewBox="0 0 20 20" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round"><path d="M10 17V3M4 9L10 3L16 9"/></svg>
    </button>
  </div>;
}
