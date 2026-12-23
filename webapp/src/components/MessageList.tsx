import React from 'react';
import type { ChatMessage, ChatResponse } from '../types/api';
import { resolveFileUrl } from '../services/api';
import { ZaloConfirm } from './ZaloConfirm';
import { BhldCard } from './Bhld';

function renderBoldText(text: string): React.ReactNode {
  const parts = text.split(/(\*\*.+?\*\*)/g);
  return parts.map((part, idx) => {
    if (part.startsWith('**') && part.endsWith('**')) {
      return <strong key={idx}>{part.slice(2, -2)}</strong>;
    }
    return <React.Fragment key={idx}>{part}</React.Fragment>;
  });
}

function withCacheBuster(url: string): string {
  return `${url}${url.includes('?') ? '&' : '?'}t=${Date.now()}`;
}

const BotResponseCard: React.FC<{
  data: ChatResponse;
  onZaloSent: (contact: string) => void;
}> = ({ data, onZaloSent }) => {
  return (
    <>
      {data.steps && data.steps.length > 0 && (
        <details className="thought-details">
          <summary>
            <span>Đã thực hiện {data.steps.length} bước tự động</span>
            <span className="thought-chevron">▸</span>
          </summary>
          <div className="thought-steps">
            {data.steps.map((s, i) => (
              <div key={i}>{s}</div>
            ))}
          </div>
        </details>
      )}

      {data.result && <p>{renderBoldText(data.result)}</p>}

      {data.table_rows && data.table_rows.length > 0 ? (
        <div className="lasa-table-wrap">
          <table className="lasa-table">
            <thead>
              <tr>
                <th>Mặt hàng / Gói cước</th>
                <th>Nhà mạng</th>
                <th>Thời hạn</th>
                <th>Dung lượng</th>
                <th className="num">SL</th>
                <th className="num">Đơn giá</th>
              </tr>
            </thead>
            <tbody>
              {data.table_rows.map((r, idx) => (
                <tr key={idx}>
                  <td>
                    <strong>{r.product}</strong>
                  </td>
                  <td>
                    <span className="code-pill">{r.carrier}</span>
                  </td>
                  <td>{r.days}</td>
                  <td>{r.data}</td>
                  <td className="num">{r.quantity}</td>
                  <td className="num">
                    <strong>{r.price}</strong>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : data.summary ? (
        <pre className="summary-pre">{data.summary}</pre>
      ) : null}

      {data.download_url && data.file && (
        <a
          href={resolveFileUrl(data.download_url)}
          className="file-card"
          target="_blank"
          rel="noreferrer"
        >
          <div className="file-card-left">
            <div className="excel-icon-box">
              <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <rect x="3" y="3" width="18" height="18" rx="2" ry="2" />
                <line x1="3" y1="9" x2="21" y2="9" />
                <line x1="3" y1="15" x2="21" y2="15" />
                <line x1="9" y1="3" x2="9" y2="21" />
                <line x1="15" y1="3" x2="15" y2="21" />
              </svg>
            </div>
            <div className="file-meta">
              <div className="file-name">{data.file}</div>
              <div className="file-sub">Bảng tính Excel • Bấm để tải xuống</div>
            </div>
          </div>
          <span className="file-open-btn">Tải file ↓</span>
        </a>
      )}

      {data.zalo_pending && data.bg_code && <ZaloConfirm data={data} onSent={onZaloSent} />}

      {data.screenshot && (
        <details className="screenshot-toggle">
          <summary>Xem ảnh chụp tra cứu trang quản trị</summary>
          <img
            src={withCacheBuster(resolveFileUrl(data.screenshot))}
            className="screenshot-img"
            alt="Admin screenshot"
          />
        </details>
      )}

      {data.error && <p className="err-text">❌ {data.error}</p>}
    </>
  );
};

interface MessageListProps {
  messages: ChatMessage[];
  isGenerating: boolean;
  bottomRef: React.RefObject<HTMLDivElement | null>;
  onZaloSent: (messageId: string, contact: string) => void;
  hideThinking?: boolean;
}

export const MessageList: React.FC<MessageListProps> = ({
  messages,
  isGenerating,
  bottomRef,
  onZaloSent,
  hideThinking,
}) => {
  return (
    <div className="chat-scroll">
      <div className="chat-thread">
        {messages.map((m) =>
          m.role === 'user' ? (
            <div key={m.id} className="msg-row user">
              {m.files.length > 0 && (
                <div className="user-attachments">
                  {m.files.map((fn, i) => (
                    <div key={i} className="attach-chip">
                      <span>📎 {fn}</span>
                    </div>
                  ))}
                </div>
              )}
              <div className="user-bubble">{m.text}</div>
            </div>
          ) : (
            <div key={m.id} className="msg-row bot">
              <div className="bot-avatar">LA</div>
              <div className="bot-content">
                {m.bhld ? (
                  <BhldCard job={m.bhld} />
                ) : m.data ? (
                  <BotResponseCard
                    data={m.data}
                    onZaloSent={(contact) => onZaloSent(m.id, contact)}
                  />
                ) : (
                  <p className="err-text">{m.errorText || 'Đã hoàn tất xử lý.'}</p>
                )}
              </div>
            </div>
          ),
        )}

        {isGenerating && !hideThinking && (
          <div className="msg-row bot">
            <div className="bot-avatar">LA</div>
            <div className="bot-content">
              <div className="lasa-thinking">
                <span className="pulse-dot" />
                <span>LASAAI đang tra cứu sản phẩm &amp; tạo báo giá...</span>
              </div>
            </div>
          </div>
        )}

        <div ref={bottomRef} />
      </div>
    </div>
  );
};
