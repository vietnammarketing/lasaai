import { RetailQuote } from './RetailQuote';
import { Markdown, hasMarkdownTable } from './Markdown';
import React, { useEffect, useState } from 'react';
import type { BhldHandover, BhldJob } from '../types/api';
import { bhldFileUrl } from '../services/api';
import { isCodexFirst } from '../services/chatHistory';

export const EMPTY_HANDOVER: BhldHandover = {
  crm_status: '',
  customer: '',
  customer_group: '',
  price_type: '',
  output: '',
  quoter: '',
};

const CRM_OPTIONS = ['Đã có hồ sơ CRM', 'Chưa có hồ sơ CRM'];
const PRICE_OPTIONS = ['Giá bán lẻ CRM', 'Giá thương mại', 'Giá theo NCC'];
const OUTPUT_OPTIONS = [
  'Báo tổng tiền trong chat',
  'Lập file Excel nháp (NHAP)',
  'Lập file Excel + PDF',
];

/** Thông tin Kinh doanh bàn giao, nhập trước khi gửi yêu cầu đầu tiên */
export const BhldHandoverPanel: React.FC<{
  value: BhldHandover;
  onChange: (v: BhldHandover) => void;
}> = ({ value, onChange }) => {
  const set = (key: keyof BhldHandover) => (
    e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>,
  ) => onChange({ ...value, [key]: e.target.value });

  return (
    <div className="bhld-handover">
      <div className="bhld-handover-title">Thông tin bàn giao (bỏ trống mục chưa rõ)</div>
      <div className="bhld-grid">
        <label>
          <span>Hồ sơ CRM</span>
          <select value={value.crm_status} onChange={set('crm_status')}>
            <option value="">— Chọn —</option>
            {CRM_OPTIONS.map((o) => (
              <option key={o}>{o}</option>
            ))}
          </select>
        </label>
        <label>
          <span>Khách hàng</span>
          <input
            value={value.customer}
            onChange={set('customer')}
            placeholder="Mã KH / MST / tên đầy đủ"
          />
        </label>
        <label>
          <span>Nhóm khách</span>
          <input
            value={value.customer_group}
            onChange={set('customer_group')}
            placeholder="Theo bàn giao"
          />
        </label>
        <label>
          <span>Loại giá</span>
          <select value={value.price_type} onChange={set('price_type')}>
            <option value="">— Chọn —</option>
            {PRICE_OPTIONS.map((o) => (
              <option key={o}>{o}</option>
            ))}
          </select>
        </label>
        <label>
          <span>Đầu ra</span>
          <select value={value.output} onChange={set('output')}>
            <option value="">— Chọn —</option>
            {OUTPUT_OPTIONS.map((o) => (
              <option key={o}>{o}</option>
            ))}
          </select>
        </label>
        <label>
          <span>Người báo giá</span>
          <input value={value.quoter} onChange={set('quoter')} placeholder="Tên nhân viên" />
        </label>
      </div>
    </div>
  );
};

const money = (n: number | null | undefined) =>
  n === null || n === undefined ? '—' : `${Math.round(n).toLocaleString('vi-VN')} ₫`;

const fileName = (p: string) => p.split(/[\\/]/).pop() || p;

function formatDuration(totalSec: number): string {
  const s = Math.max(0, Math.floor(totalSec));
  const h = Math.floor(s / 3600);
  const m = Math.floor((s % 3600) / 60);
  const rem = s % 60;
  if (h > 0) return `${h}:${String(m).padStart(2, '0')}:${String(rem).padStart(2, '0')}`;
  return `${m}:${String(rem).padStart(2, '0')}`;
}

function useJobTimers(job: BhldJob) {
  const isTicking =
    job.status === 'queued' || job.status === 'running' || job.status === 'need_info';
  const [nowSec, setNowSec] = useState(() => Date.now() / 1000);

  useEffect(() => {
    setNowSec(Date.now() / 1000);
    if (!isTicking) return;
    const t = window.setInterval(() => setNowSec(Date.now() / 1000), 1000);
    return () => window.clearInterval(t);
  }, [isTicking, job.status, job.updated_at, job.started_at]);

  const turnElapsed =
    job.status === 'running' && job.started_at
      ? Math.max(0, nowSec - job.started_at)
      : 0;

  const activeSec =
    job.status === 'running' && job.started_at
      ? (job.active_completed_seconds ?? 0) + turnElapsed
      : job.active_seconds ??
        job.active_completed_seconds ??
        Math.max(0, (job.updated_at || job.created_at) - job.created_at);

  const waitLive =
    job.status === 'need_info' && job.wait_started_at
      ? (job.waiting_completed_seconds ?? 0) + Math.max(0, nowSec - job.wait_started_at)
      : job.waiting_seconds ?? job.waiting_completed_seconds ?? 0;

  const endRef =
    isTicking
      ? nowSec
      : job.finished_at ?? job.updated_at ?? nowSec;
  const totalSec = Math.max(
    activeSec + waitLive,
    Math.max(0, endRef - (job.created_at || endRef)),
  );

  return {
    turnLabel: formatDuration(turnElapsed),
    totalLabel: formatDuration(totalSec),
    activeLabel: formatDuration(activeSec),
    waitLabel: formatDuration(waitLive),
    waitSec: waitLive,
  };
}

export const BhldCard: React.FC<{ job: BhldJob }> = ({ job }) => {
  const active = job.status === 'queued' || job.status === 'running';
  const waiting = job.status === 'need_info';
  const timers = useJobTimers(job);
  const r = job.result;
  const hasPrice = !!r?.lines?.some((l) => l.unit_price != null || l.amount != null);
  // Báo giá, lên đơn: hiển thị nguyên văn câu trả lời của Codex như trên ChatGPT,
  // app không dựng thêm bảng, tổng, khung câu hỏi hay biểu tượng trạng thái.
  const fullAnswer = !!r && !r.retail && isCodexFirst(job.skill_id || '');

  return (
    <>
      <div
        className="mb-2 flex flex-wrap items-center gap-2 text-[11px]"
        style={{ color: '#475569' }}
      >
        <span
          className="rounded-full border px-2 py-0.5 font-semibold"
          style={{ background: '#f8fafc', borderColor: '#e2e8f0', color: '#334155' }}
          title="Tổng thời gian từ lúc bắt đầu phiên đến hiện tại / lúc hoàn tất"
        >
          ⏱️ Tổng: {timers.totalLabel}
        </span>
        <span
          className="rounded-full border px-2 py-0.5 font-semibold"
          style={{ background: '#eff6ff', borderColor: '#bfdbfe', color: '#1d4ed8' }}
          title="Thời gian AI và hệ thống chạy thực tế (đã trừ thời gian chờ Sale xác nhận/nhập liệu)"
        >
          ⚡ Chạy thực tế: {timers.activeLabel}
        </span>
        {(waiting || timers.waitSec >= 1) && (
          <span
            className="rounded-full border px-2 py-0.5 font-semibold"
            style={{
              background: waiting ? '#fffbeb' : '#f8fafc',
              borderColor: waiting ? '#fde68a' : '#e2e8f0',
              color: waiting ? '#b45309' : '#64748b',
            }}
            title="Thời gian phiên tạm dừng chờ Sale xác nhận hoặc nhập thêm thông tin"
          >
            ⏳ Chờ Sale xác nhận: {timers.waitLabel}
          </span>
        )}
      </div>

      {job.progress.length > 0 && (
        <details className="thought-details" open={active}>
          <summary>
            <span>
              {active ? 'Đang làm' : 'Đã làm'} {job.progress.length} bước
            </span>
            <span className="thought-chevron">▸</span>
          </summary>
          <div className="thought-steps">
            {job.progress.map((s, i) => (
              <div key={i}>{s}</div>
            ))}
          </div>
        </details>
      )}

      {active && (
        <div className="lasa-thinking">
          <span className="pulse-dot" />
          <span>
            {job.status === 'queued'
              ? 'Đang chờ báo giá khác chạy xong...'
              : `Đang tra CRM, giá và xử lý nghiệp vụ... (lượt này ${timers.turnLabel})`}
          </span>
        </div>
      )}

      {!active && job.error && <p className="err-text">❌ {job.error}</p>}

      {/* Phiên khách lẻ cũ, trước khi Codex tự viết câu trả lời */}
      {!active && r?.retail && <RetailQuote result={r} />}
      {!active && r && !r.retail && (
        <>
          <Markdown
            text={r.message}
            prefix={fullAnswer ? '' : r.status === 'need_info' ? '❓ ' : r.status === 'done' ? '✅ ' : ''}
          />
          {r.quote_number && (
            <p>
              <span className="code-pill">Số {r.quote_number}</span>
            </p>
          )}

          {!fullAnswer && r.questions.length > 0 && (
            <div className="bhld-box bhld-questions">
              <strong>Cần anh/chị trả lời (gõ vào ô chat bên dưới):</strong>
              <ol>
                {r.questions.map((q, i) => (
                  <li key={i}>{q}</li>
                ))}
              </ol>
            </div>
          )}

          {!fullAnswer && r.lines.length > 0 && (hasPrice || !hasMarkdownTable(r.message)) && (
            <div className="lasa-table-wrap">
              <table className="lasa-table">
                <thead>
                  <tr>
                    <th>Mã / Hàng hóa</th>
                    <th>ĐVT</th>
                    <th className="num">SL</th>
                    {hasPrice && <th className="num">Đơn giá</th>}
                    {hasPrice && <th className="num">Thành tiền</th>}
                    <th>Có thể giao</th>
                  </tr>
                </thead>
                <tbody>
                  {r.lines.map((l, i) => (
                    <tr key={i}>
                      <td>
                        {l.code && <span className="code-pill">{l.code}</span>}{' '}
                        <strong>{l.name}</strong>
                        {l.note && <div className="bhld-note">{l.note}</div>}
                      </td>
                      <td>{l.unit}</td>
                      <td className="num">{l.quantity ?? '—'}</td>
                      {hasPrice && <td className="num">{money(l.unit_price)}</td>}
                      {hasPrice && (
                        <td className="num">
                          <strong>{money(l.amount)}</strong>
                        </td>
                      )}
                      <td>{l.availability}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

          {!fullAnswer && (r.totals.before_vat !== null || r.totals.total !== null) && (
            <div className="bhld-totals">
              <div>
                <span>Trước VAT</span>
                <strong>{money(r.totals.before_vat)}</strong>
              </div>
              <div>
                <span>VAT</span>
                <strong>{money(r.totals.vat)}</strong>
              </div>
              <div className="grand">
                <span>Tổng cộng</span>
                <strong>{money(r.totals.total)}</strong>
              </div>
            </div>
          )}

          {fullAnswer && (r.warnings.length > 0 || r.pending.length > 0) && (
            <details className="bhld-internal-notes" style={{ fontSize: 13, color: '#64748b', marginTop: 6 }}>
              <summary style={{ cursor: 'pointer' }}>Ghi chú nội bộ ({r.warnings.length + r.pending.length})</summary>
              <ul style={{ margin: '6px 0 0 18px' }}>
                {[...r.warnings, ...r.pending].map((w, i) => (
                  <li key={i}>{w}</li>
                ))}
              </ul>
            </details>
          )}
          {!fullAnswer && r.warnings.length > 0 && (
            <div className="bhld-box bhld-warn">
              {r.warnings.map((w, i) => (
                <div key={i}>⚠️ {w}</div>
              ))}
            </div>
          )}

          {!fullAnswer && r.pending.length > 0 && (
            <div className="bhld-box">
              <strong>Đang chờ xác nhận:</strong>
              <ul>
                {r.pending.map((p, i) => (
                  <li key={i}>{p}</li>
                ))}
              </ul>
            </div>
          )}

          {r.files.map((f) => (
            <a
              key={f}
              href={bhldFileUrl(f)}
              className="file-card"
              target="_blank"
              rel="noreferrer"
              title={f}
            >
              <div className="file-card-left">
                <div className="excel-icon-box">{/\.pdf$/i.test(f) ? 'PDF' : 'XLS'}</div>
                <div className="file-meta">
                  <div className="file-name">{fileName(f)}</div>
                  <div className="file-sub">{r.quote_number && /\.xlsx$/i.test(f) ? 'Excel nội bộ · Có giá vốn, không gửi khách' : f}</div>
                </div>
              </div>
              <span className="file-open-btn">Tải file ↓</span>
            </a>
          ))}
        </>
      )}
    </>
  );
};
