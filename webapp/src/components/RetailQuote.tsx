import { useState } from 'react';
import type { BhldResult } from '../types/api';
import './RetailQuote.css';

const money = (n: number) => n.toLocaleString('vi-VN') + ' đ';

export function RetailQuote({ result: r }: { result: BhldResult }) {
  const [copyLabel, setCopyLabel] = useState('Sao chép');
  const info = r.retail!;
  const rates = new Set(r.lines.map(line => line.vat_percent));
  const rate = rates.size === 1 ? r.lines[0]?.vat_percent : null;
  const copy = async () => {
    try {
      await navigator.clipboard.writeText(info.zalo);
      setCopyLabel('Đã sao chép');
    } catch {
      setCopyLabel('Hãy chọn và sao chép nội dung bên dưới');
    }
  };
  const notes = [...new Set([...r.warnings, ...r.pending, ...r.questions].filter(Boolean))];
  return <section className="retail-quote">
    <h3>Báo giá lẻ sơ bộ{r.customer ? ' cho ' + r.customer : ''}</h3>
    {!!r.lines.length && <div className="retail-scroll"><table>
      <thead><tr><th>Sản phẩm</th><th>SL</th><th>Đơn giá đã gồm VAT</th><th>Thành tiền đã gồm VAT</th></tr></thead>
      <tbody>{r.lines.map((line,i) => {
        const estimate = line.price_basis === 'estimate';
        return <tr key={i}>
          <td>{line.name} {line.code && !line.name.includes(line.code) && <strong>{line.code}</strong>}</td>
          <td>{line.quantity ?? '—'} {line.unit.toLowerCase()}</td>
          <td>{line.unit_price == null ? 'Chờ giá' : (estimate ? '≈ ' : '') + money(line.unit_price) + '/' + line.unit.toLowerCase()}</td>
          <td><strong>{line.amount == null ? '—' : money(line.amount)}</strong>{estimate && line.amount != null && <small>tạm tính</small>}</td>
        </tr>;
      })}</tbody>
    </table></div>}
    {info.projected != null && <p><strong>{info.missing.length ? 'Tạm tính các dòng có giá' : info.estimates ? 'Tổng tiền hàng dự kiến' : 'Tổng tiền hàng'} {money(info.projected)}</strong>, đã gồm VAT{rate != null && ' ' + rate + '%'}.</p>}
    {info.estimates && info.confirmed > 0 && <p>Phần đã xác nhận giá {money(info.confirmed)}.</p>}
    {!!info.missing.length && <p>Chưa tính {info.missing.join(', ')}.</p>}
    {info.shipping != null && <p>Phí giao hàng {money(info.shipping)}.{!!info.shipping && r.totals.total != null && <strong> Tổng thanh toán {money(r.totals.total)}</strong>}</p>}
    <p>{r.message || (info.shipping == null ? 'Phí giao hàng đang chờ xác nhận.' : '')}</p>
    {r.lines.map((line,i) => (line.availability || line.note) && <p key={i}><strong>{line.code || line.name}. </strong>{line.availability} {line.note}</p>)}
    {info.zalo && <><div className="retail-heading"><strong>Tin nhắn Zalo</strong><button type="button" onClick={copy}>{copyLabel}</button></div>
      <blockquote>{info.zalo}</blockquote></>}
    {!!notes.length && <details><summary>Lưu ý và câu hỏi cho Kinh doanh ({notes.length})</summary><ul>{notes.map(n => <li key={n}>{n}</li>)}</ul></details>}
  </section>;
}
