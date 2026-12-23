import React, { useState } from 'react';
import type { ChatResponse, ZaloSendResponse } from '../types/api';
import { sendZaloQuote } from '../services/api';

interface ZaloConfirmProps {
  data: ChatResponse;
  onSent: (contact: string) => void;
}

export const ZaloConfirm: React.FC<ZaloConfirmProps> = ({ data, onSent }) => {
  const [contact, setContact] = useState(data.zalo_contact || '');
  const [message, setMessage] = useState(data.zalo_message || '');
  const [sending, setSending] = useState(false);
  const [outcome, setOutcome] = useState<ZaloSendResponse | null>(null);
  const [failure, setFailure] = useState('');

  if (data.zalo_sent) {
    return (
      <div className="zalo-confirm sent">
        ✅ Đã gửi báo giá qua Zalo cho <strong>{data.zalo_contact}</strong>
      </div>
    );
  }

  // Tin nhắn đã gửi nhưng file lỗi: khóa người nhận, lần sau chỉ gửi lại file
  const messageSent = outcome?.message_sent ?? false;

  const handleSend = async () => {
    setSending(true);
    setFailure('');
    try {
      const res = await sendZaloQuote({
        bg_code: data.bg_code || '',
        contact: contact.trim(),
        message: message.trim(),
        skip_message: messageSent,
      });
      setOutcome(res);
      if (res.sent) onSent(contact.trim());
      else setFailure(res.error || 'Chưa gửi được.');
    } catch (err: any) {
      setFailure(
        err?.name === 'AuthError'
          ? `${err.message} Chưa gửi gì qua Zalo.`
          : `Mất kết nối máy chủ (${err?.message || 'không xác định'}). Kiểm tra trên Zalo trước khi gửi lại.`,
      );
    } finally {
      setSending(false);
    }
  };

  return (
    <div className="zalo-confirm">
      <div className="zalo-confirm-title">Xác nhận gửi Zalo</div>
      <label>
        Người nhận (đúng tên hiển thị trên Zalo)
        <input
          value={contact}
          onChange={(e) => setContact(e.target.value)}
          disabled={sending || messageSent}
        />
      </label>
      <label>
        Nội dung
        <textarea
          rows={3}
          value={message}
          onChange={(e) => setMessage(e.target.value)}
          disabled={sending || messageSent}
        />
      </label>
      {failure && <p className="err-text">⚠️ {failure}</p>}
      {!messageSent && outcome && outcome.suggestions.length > 0 && (
        <div className="zalo-suggestions">
          <span>Tên gần giống:</span>
          {outcome.suggestions.map((name) => (
            <button key={name} type="button" onClick={() => setContact(name)} disabled={sending}>
              {name}
            </button>
          ))}
        </div>
      )}
      <button
        type="button"
        className="zalo-send-btn"
        onClick={handleSend}
        disabled={sending || !contact.trim() || !message.trim()}
      >
        {sending ? 'Đang gửi...' : messageSent ? 'Gửi lại file' : 'Gửi Zalo'}
      </button>
    </div>
  );
};
