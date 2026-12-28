import { VoiceBar } from './VoiceBar';
import React, { useEffect, useRef, useState } from 'react';
import type { AttachedFile } from '../types/api';

/** Gợi ý mờ: chỗ cần điền <...> hiện thành ô nhạt thay cho dấu ngoặc. */
const GhostText: React.FC<{ text: string }> = ({ text }) => (
  <div className="composer-ghost" aria-hidden="true">
    {text.split('\n').map((line, i) => (
      <div key={i}>
        {line.split(/(<[^<>]+>)/).map((part, k) =>
          /^<[^<>]+>$/.test(part) ? <span key={k} className="ghost-field">{part.slice(1, -1)}</span> : part,
        )}
      </div>
    ))}
  </div>
);

interface ComposerProps {
  value: string;
  onChange: (val: string) => void;
  attachedFiles: AttachedFile[];
  onAddFile: (file: File) => void;
  onRemoveFile: (index: number) => void;
  isGenerating: boolean;
  onSend: (text?: string) => void;
  onStop: () => void;
  placeholder?: string;
  ghostSuggestion?: string;
}

export const Composer: React.FC<ComposerProps> = ({
  value,
  onChange,
  attachedFiles,
  onAddFile,
  onRemoveFile,
  isGenerating,
  onSend,
  onStop,
  placeholder,
  ghostSuggestion,
}) => {
  const textareaRef = useRef<HTMLTextAreaElement | null>(null);
  const fileInputRef = useRef<HTMLInputElement | null>(null);
  const recognitionRef = useRef<any>(null);
  const [isRecording, setIsRecording] = useState(false);

  const [pending, setPending] = useState(false);
  const sendAfterStop = useRef(false);
  const stopTimer = useRef<number | undefined>(undefined);
  const finishDictation = (send: boolean) => {
    const rec = recognitionRef.current;
    if (!rec || pending) return;
    sendAfterStop.current = send;
    setPending(true);
    stopTimer.current = window.setTimeout(() => {
      if (recognitionRef.current !== rec) return;
      sendAfterStop.current = false;
      rec.onend();
      rec.abort();
      setMicStatus('Nhận dạng quá lâu. Kiểm tra lại nội dung trước khi gửi.');
    }, 7000);
    rec.stop();
  };
  const [micStatus, setMicStatus] = useState('');
  const cancelDictation = () => {
    const rec = recognitionRef.current;
    recognitionRef.current = null;
    clearTimeout(stopTimer.current);
    rec?.abort();
    setIsRecording(false);
    setMicStatus('');
  };

  useEffect(() => () => {
    const rec = recognitionRef.current;
    recognitionRef.current = null;
    clearTimeout(stopTimer.current);
    rec?.abort();
  }, []);

  const sendCurrent = () => {
    cancelDictation();
    onSend();
  };

  const activeGhost = !isRecording && !value.trim() && !isGenerating && ghostSuggestion ? ghostSuggestion.trim() : '';

  useEffect(() => {
    const el = textareaRef.current;
    if (!el) return;
    el.style.height = 'auto';
    el.style.height = `${Math.min(Math.max(el.scrollHeight, 24), 320)}px`;
  }, [value, activeGhost]);

  // Chọn ô cần điền kế tiếp dạng <...> sau vị trí con trỏ (quay vòng về đầu)
  const selectNextField = (text: string, from: number) => {
    const re = /<[^<>\n]+>/g;
    const all = Array.from(text.matchAll(re));
    if (!all.length) return false;
    const next = all.find((m) => (m.index ?? 0) >= from) || all[0];
    requestAnimationFrame(() => {
      const el = textareaRef.current;
      if (el) {
        el.focus();
        el.setSelectionRange(next.index ?? 0, (next.index ?? 0) + next[0].length);
      }
    });
    return true;
  };

  const acceptGhostSuggestion = () => {
    if (!activeGhost) return;
    onChange(activeGhost);
    if (selectNextField(activeGhost, 0)) return;
    requestAnimationFrame(() => {
      const el = textareaRef.current;
      if (el) {
        el.focus();
        el.setSelectionRange(activeGhost.length, activeGhost.length);
      }
    });
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    const native = e.nativeEvent as KeyboardEvent;
    if (e.key === 'Tab' && activeGhost && !native.isComposing) {
      e.preventDefault();
      acceptGhostSuggestion();
      return;
    }
    if (e.key === 'Tab' && !e.shiftKey && !native.isComposing && /<[^<>\n]+>/.test(value)) {
      const el = e.currentTarget;
      const from = el.selectionStart === el.selectionEnd ? el.selectionStart : el.selectionEnd;
      e.preventDefault();
      selectNextField(value, from);
      return;
    }
    if (e.key === 'Enter' && !e.shiftKey && !native.isComposing && native.keyCode !== 229) {
      e.preventDefault();
      if (!isGenerating && (value.trim() || attachedFiles.length > 0)) {
        sendCurrent();
      }
    }
  };

  const handlePaste = (e: React.ClipboardEvent<HTMLTextAreaElement>) => {
    const items = e.clipboardData?.items;
    if (!items) return;
    for (const item of Array.from(items)) {
      if (item.kind === 'file') {
        const file = item.getAsFile();
        if (file) onAddFile(file);
      }
    }
  };

  const handleDrop = (e: React.DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    if (e.dataTransfer?.files?.length) {
      Array.from(e.dataTransfer.files).forEach(onAddFile);
    }
  };

  const toggleDictation = () => {
    if (recognitionRef.current || isGenerating) return;
    setPending(false);
    sendAfterStop.current = false;
    const win = window as any;
    const SpeechRecognition = win.SpeechRecognition || win.webkitSpeechRecognition;
    if (!window.isSecureContext) {
      setMicStatus('Để dùng mic, hãy mở ứng dụng qua HTTPS hoặc localhost.');
      return;
    }
    if (!SpeechRecognition) {
      setMicStatus('Trình duyệt chưa hỗ trợ nhận dạng giọng nói. Hãy thử Chrome hoặc mic trên bàn phím.');
      return;
    }
    const rec = new SpeechRecognition();
    rec.lang = 'vi-VN';
    rec.interimResults = true;
    rec.continuous = true;
    recognitionRef.current = rec;
    setIsRecording(true);
    setMicStatus('');
    const prefix = value.trimEnd();
    let transcript = '';
    let complete = false;
    const finish = (message: string) => {
      if (recognitionRef.current !== rec) return;
      recognitionRef.current = null;
      clearTimeout(stopTimer.current);
      setPending(false);
      setIsRecording(false);
      setMicStatus(message);
      if (!transcript) return;
      const text = [prefix, transcript].filter(Boolean).join(' ');
      if (sendAfterStop.current && complete && !message) {
        onSend(text);
      } else {
        onChange(text);
        if (sendAfterStop.current && !complete && !message) {
          setMicStatus('Chưa nhận dạng xong. Hãy kiểm tra văn bản trước khi gửi.');
        }
      }
    };
    rec.onresult = (event: any) => {
      if (recognitionRef.current !== rec) return;
      const parts: string[] = [];
      complete = event.results.length > 0;
      for (let i = 0; i < event.results.length; i++) {
        const result = event.results[i];
        const text = result[0]?.transcript?.trim();
        if (text) parts.push(text);
        if (!result.isFinal) complete = false;
      }
      if (parts.length) transcript = parts.join(' ');
    };
    rec.onend = () => finish(transcript ? '' : 'Chưa nhận được lời nói. Hãy kiểm tra mic và thử lại.');
    rec.onerror = (event: { error: string }) => {
      const errors: Record<string, string> = {
        'not-allowed': 'Hãy cho phép truy cập mic trong trình duyệt và cài đặt hệ thống.',
        'service-not-allowed': 'Trình duyệt đã chặn dịch vụ nhận dạng giọng nói.',
        'audio-capture': 'Không nhận được âm thanh. Kiểm tra thiết bị đầu vào.',
        'no-speech': 'Chưa nghe thấy lời nói. Nhấn mic để thử lại.',
        network: 'Không kết nối được dịch vụ nhận dạng giọng nói. Kiểm tra mạng và thử lại.',
        aborted: '',
      };
      finish(errors[event.error] ?? 'Không nhận dạng được giọng nói. Vui lòng thử lại.');
    };
    try {
      rec.start();
    } catch {
      finish('Không mở được mic. Kiểm tra quyền truy cập và thử lại.');
    }
  };

  if (isRecording) {
    return <div className="composer-outer">
      <VoiceBar cancel={cancelDictation} finish={finishDictation} pending={pending} />
    </div>;
  }

  const canSend = value.trim().length > 0 || attachedFiles.length > 0;

  return (
    <div className="composer-outer">
      <div
        className="composer-box"
        onDragOver={(e) => e.preventDefault()}
        onDrop={handleDrop}
      >
        {attachedFiles.length > 0 && (
          <div className="attachment-bar has-files">
            {attachedFiles.map((f, idx) => (
              <div key={`${f.name}-${idx}`} className="attach-chip">
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#475569" strokeWidth="2">
                  <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" />
                  <polyline points="14 2 14 8 20 8" />
                </svg>
                <span>{f.name}</span>
                <button type="button" className="attach-remove" onClick={() => onRemoveFile(idx)}>
                  ×
                </button>
              </div>
            ))}
          </div>
        )}

        {micStatus && <div role="status" style={{fontSize: 13, padding: '4px 10px', color: isRecording ? '#185aa5' : '#984311'}}>{micStatus}</div>}
        <div className="composer-input" onClick={() => textareaRef.current?.focus()}>
        {activeGhost && <GhostText text={activeGhost} />}
        <textarea
          ref={textareaRef}
          id="prompt-textarea"
          rows={1}
          aria-placeholder={activeGhost || undefined}
          value={value}
          onChange={(e) => { cancelDictation(); onChange(e.target.value); }}
          onKeyDown={handleKeyDown}
          onPaste={handlePaste}
          placeholder={
            activeGhost
              ? ''
              : placeholder || 'Nhập nội dung yêu cầu báo giá... (Enter để gửi, Shift + Enter xuống dòng)'
          }
          // Điện thoại: không tự bật bàn phím khi mở app (che mất giao diện)
          autoFocus={!window.matchMedia('(pointer: coarse)').matches}
        />
        </div>

        <div className="composer-actions">
          <div className="composer-left-tools">
            <input
              ref={fileInputRef}
              type="file"
              multiple
              hidden
              onChange={(e) => {
                if (e.target.files?.length) {
                  Array.from(e.target.files).forEach(onAddFile);
                  e.target.value = '';
                }
              }}
            />
            <button
              type="button"
              className="tool-circle-btn"
              onClick={() => fileInputRef.current?.click()}
              title="Đính kèm tệp danh mục / yêu cầu"
            >
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <line x1="12" y1="5" x2="12" y2="19" />
                <line x1="5" y1="12" x2="19" y2="12" />
              </svg>
            </button>


            {activeGhost && (
              <button
                type="button"
                className="tool-pill-btn"
                onClick={acceptGhostSuggestion}
                title="Nhấn phím Tab hoặc bấm vào đây để điền nhanh câu gợi ý vào ô nhập"
                style={{
                  background: '#eef2ff',
                  borderColor: '#c7d2fe',
                  color: '#3730a3',
                }}
              >
                <span style={{ fontWeight: 700, fontSize: 11 }}>Tab ↹</span>
                <span>Nhận gợi ý</span>
              </button>
            )}
          </div>

          <div className="composer-right-tools">
            <button
              type="button"
              className={`tool-circle-btn ${isRecording ? 'recording' : ''}`}
              disabled={isGenerating}
              onClick={toggleDictation}
              aria-pressed={isRecording}
              aria-label={isRecording ? 'Dừng mic' : 'Nhập bằng giọng nói'}
              title={isRecording ? 'Dừng mic' : 'Nhập bằng giọng nói'}
            >
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.9" strokeLinecap="round" strokeLinejoin="round">
                <path d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z" />
                <path d="M19 10v2a7 7 0 0 1-14 0v-2" />
                <line x1="12" y1="19" x2="12" y2="23" />
                <line x1="8" y1="23" x2="16" y2="23" />
              </svg>
            </button>

            <button
              type="button"
              className="send-circle-btn"
              onClick={isGenerating ? onStop : sendCurrent}
              disabled={!isGenerating && !canSend}
              title={isGenerating ? 'Dừng xử lý' : 'Thực hiện (Enter)'}
            >
              {isGenerating ? (
                <svg width="18" height="18" viewBox="0 0 24 24">
                  <rect x="6" y="6" width="12" height="12" rx="2" fill="currentColor" />
                </svg>
              ) : (
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.4" strokeLinecap="round" strokeLinejoin="round">
                  <line x1="12" y1="19" x2="12" y2="5" />
                  <polyline points="5 12 12 5 19 12" />
                </svg>
              )}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};
