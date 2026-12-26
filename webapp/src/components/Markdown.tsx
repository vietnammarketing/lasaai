import React from 'react';

/**
 * Hiển thị Markdown cơ bản do AI trả về: đoạn văn, tiêu đề, danh sách, bảng (|...|),
 * **đậm**, *nghiêng*, `code` và [link](url). Không dùng HTML thô nên không chèn được script.
 * Link http(s) mở tab mới; link file:// (ổ mạng) hiện dạng chữ kèm đường dẫn khi rê chuột.
 */

const INLINE = /(\*\*[^*]+\*\*|`[^`]+`|\[[^\]]+\]\([^)\s]+\)|\*[^*\s][^*]*\*)/g;

function inline(text: string, keyBase = ''): React.ReactNode[] {
  return text.split(INLINE).map((part, i) => {
    const key = `${keyBase}-${i}`;
    if (!part) return null;
    if (part.startsWith('**') && part.endsWith('**') && part.length > 4) {
      return <strong key={key}>{inline(part.slice(2, -2), key)}</strong>;
    }
    if (part.startsWith('`') && part.endsWith('`') && part.length > 2) {
      return <code key={key} className="code-pill">{part.slice(1, -1)}</code>;
    }
    const link = part.match(/^\[([^\]]+)\]\(([^)\s]+)\)$/);
    if (link) {
      const [, label, href] = link;
      if (/^https?:\/\//i.test(href)) {
        return (
          <a key={key} href={href} target="_blank" rel="noopener noreferrer">
            {label}
          </a>
        );
      }
      let path = href;
      try {
        path = decodeURIComponent(href.replace(/^file:\/\//i, ''));
      } catch {
        /* giữ nguyên nếu không giải mã được */
      }
      return (
        <span key={key} className="md-filelink" title={path}>
          📁 {label}
        </span>
      );
    }
    if (part.startsWith('*') && part.endsWith('*') && part.length > 2) {
      return <em key={key}>{part.slice(1, -1)}</em>;
    }
    return <React.Fragment key={key}>{part}</React.Fragment>;
  });
}

/** Khối ``` : đoạn văn để dán đi nơi khác (tin Zalo...), có nút sao chép như ChatGPT. */
const CopyBlock: React.FC<{ text: string }> = ({ text }) => {
  const [label, setLabel] = React.useState('Sao chép');
  const copy = async () => {
    try {
      await navigator.clipboard.writeText(text);
      setLabel('Đã sao chép');
      window.setTimeout(() => setLabel('Sao chép'), 2000);
    } catch {
      setLabel('Hãy bôi đen để sao chép');
    }
  };
  return (
    <div className="md-copy">
      <button type="button" onClick={copy}>{label}</button>
      <div>{text}</div>
    </div>
  );
};

const isTableRow = (l: string) => /^\s*\|.*\|\s*$/.test(l);
const isDivider = (l: string) => /^\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?\s*$/.test(l);
const cells = (l: string) => l.trim().replace(/^\||\|$/g, '').split('|').map((c) => c.trim());

/** Có bảng Markdown trong nội dung không (để tránh vẽ trùng bảng khác) */
export function hasMarkdownTable(text: string | null | undefined): boolean {
  const lines = (text || '').split('\n');
  return lines.some((l, i) => isTableRow(l) && i + 1 < lines.length && isDivider(lines[i + 1]));
}

export const Markdown: React.FC<{ text: string; prefix?: React.ReactNode }> = ({ text, prefix }) => {
  const lines = (text || '').replace(/\r\n/g, '\n').split('\n');
  const blocks: React.ReactNode[] = [];
  let i = 0;
  let first = true;
  const lead = () => {
    const p = first ? prefix : null;
    first = false;
    return p;
  };

  while (i < lines.length) {
    const line = lines[i];
    if (!line.trim()) {
      i++;
      continue;
    }

    if (/^\s*```/.test(line)) {
      const body: string[] = [];
      i++;
      while (i < lines.length && !/^\s*```/.test(lines[i])) body.push(lines[i++]);
      i++;
      blocks.push(<CopyBlock key={`c${i}`} text={body.join('\n').trim()} />);
      continue;
    }

    // Bảng: dòng tiêu đề + dòng |---|
    if (isTableRow(line) && i + 1 < lines.length && isDivider(lines[i + 1])) {
      const head = cells(line);
      const aligns = cells(lines[i + 1]).map((c) => (c.endsWith(':') ? 'num' : ''));
      const body: string[][] = [];
      i += 2;
      while (i < lines.length && isTableRow(lines[i])) body.push(cells(lines[i++]));
      blocks.push(
        <div className="lasa-table-wrap" key={`t${i}`}>
          <table className="lasa-table md-table">
            <thead>
              <tr>
                {head.map((h, c) => (
                  <th key={c} className={aligns[c]}>{inline(h, `h${i}${c}`)}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {body.map((row, r) => {
                const total = /^\*\*\s*tổng/i.test(row[0] || '');
                return (
                  <tr key={r} className={total ? 'md-total' : undefined}>
                    {head.map((_, c) => (
                      <td key={c} className={aligns[c]}>{inline(row[c] ?? '', `c${i}${r}${c}`)}</td>
                    ))}
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>,
      );
      continue;
    }

    const h = line.match(/^(#{1,4})\s+(.*)$/);
    if (h) {
      blocks.push(<div key={`h${i}`} className="md-heading">{lead()}{inline(h[2], `hd${i}`)}</div>);
      i++;
      continue;
    }

    if (/^\s*([-*•]|\d+[.)])\s+/.test(line)) {
      const ordered = /^\s*\d+[.)]/.test(line);
      const items: string[] = [];
      while (i < lines.length && /^\s*([-*•]|\d+[.)])\s+/.test(lines[i])) {
        items.push(lines[i].replace(/^\s*([-*•]|\d+[.)])\s+/, ''));
        i++;
      }
      const Tag = ordered ? 'ol' : 'ul';
      const p = lead();
      if (p) blocks.push(<p key={`lp${i}`}>{p}</p>);
      blocks.push(
        <Tag key={`l${i}`} className="md-list">
          {items.map((it, k) => (
            <li key={k}>{inline(it, `li${i}${k}`)}</li>
          ))}
        </Tag>,
      );
      continue;
    }

    // Đoạn văn: gom các dòng liền nhau
    const para: string[] = [];
    while (
      i < lines.length &&
      lines[i].trim() &&
      !(isTableRow(lines[i]) && i + 1 < lines.length && isDivider(lines[i + 1])) &&
      !/^(#{1,4})\s+/.test(lines[i]) &&
      !/^\s*```/.test(lines[i]) &&
      !/^\s*([-*•]|\d+[.)])\s+/.test(lines[i])
    ) {
      para.push(lines[i++]);
    }
    blocks.push(
      <p key={`p${i}`}>
        {lead()}
        {para.map((l, k) => (
          <React.Fragment key={k}>
            {k > 0 && <br />}
            {inline(l, `p${i}${k}`)}
          </React.Fragment>
        ))}
      </p>,
    );
  }
  return <div className="md-body">{blocks}</div>;
};
