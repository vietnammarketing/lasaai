import type { BhldHistory, BhldHistorySession, ChatMessage, ChatSession } from '../types/api';

type BotMessage = Extract<ChatMessage, { role: 'bot' }>;
type UserMessage = Extract<ChatMessage, { role: 'user' }>;

const lastJobTime = (s: ChatSession): number =>
  Math.max(0, ...s.messages.map((m) => (m.role === 'bot' && m.bhld?.updated_at) || 0));

/** Câu sale đã gõ còn giữ trong trình duyệt, bỏ các câu gửi lỗi (không tới máy chủ). */
const localTexts = (s?: ChatSession): UserMessage[] =>
  (s?.messages || []).filter((m, i, all): m is UserMessage => {
    const next = all[i + 1];
    return m.role === 'user' && !(next?.role === 'bot' && (next as BotMessage).errorText);
  });

function toSession(srv: BhldHistorySession, local?: ChatSession): ChatSession {
  const typed = localTexts(local);
  const messages: ChatMessage[] = srv.items.flatMap((it, i): ChatMessage[] => [
    {
      id: `${srv.job_id}_u${i}`,
      role: 'user',
      text: it.text ?? typed[i]?.text ?? '(Câu này gõ ở máy khác trước khi có lưu lịch sử chung)',
      files: it.files,
    },
    { id: `${srv.job_id}_b${i}`, role: 'bot', bhld: it.job },
  ]);
  const first = messages[0]?.role === 'user' ? messages[0].text : '';
  return {
    id: local?.id || `srv_${srv.job_id}`,
    title: local?.title || first.split('\n')[0].slice(0, 48),
    createdAt: local?.createdAt || srv.created_at * 1000,
    module: 'bhld',
    skillId: srv.skill_id,
    bhldJobId: srv.job_id,
    messages,
  };
}

/** Phiên cũ chưa ghi skill đều là báo giá khách trực tiếp (skill mặc định của máy chủ). */
/** Skill Codex làm toàn bộ: hiện nguyên văn câu trả lời và câu gợi ý của Codex. */
export const isCodexFirst = (skillId: string) =>
  skillId.startsWith('lasa-bao-gia-') || skillId === 'lasa-len-don-ban-tieu-chuan';
export const DEFAULT_SKILL_ID = 'lasa-bao-gia-khach-truc-tiep';

/** Giữ các phiên mới nhất của TỪNG skill, để skill dùng nhiều không đẩy mất phiên của skill khác. */
export function keepPerSkill(sessions: ChatSession[], limit = 50): ChatSession[] {
  const count: Record<string, number> = {};
  return sessions.filter((s) => {
    const key = s.skillId || DEFAULT_SKILL_ID;
    count[key] = (count[key] || 0) + 1;
    return count[key] <= limit;
  });
}

/** Gộp lịch sử máy chủ vào danh sách đang có. busyId: phiên máy này đang gửi/chờ, để luồng chờ tự cập nhật. */
export function mergeHistory(prev: ChatSession[], h: BhldHistory, busyId: string | null): ChatSession[] {
  const hidden = new Set(h.hidden);
  const byJob = new Map(h.sessions.map((s) => [s.job_id, s]));
  const seen = new Set<string>();
  let changed = false;
  const next: ChatSession[] = [];
  for (const s of prev) {
    if (s.bhldJobId && hidden.has(s.bhldJobId)) {
      changed = true;
      continue;
    }
    const srv = s.bhldJobId ? byJob.get(s.bhldJobId) : undefined;
    if (srv) seen.add(srv.job_id);
    // Máy kia đã gửi thêm lượt mới thì lấy theo máy chủ, kể cả khi máy này đang chờ
    const turns = s.messages.filter((m) => m.role === 'bot' && m.bhld).length;
    if (srv && srv.updated_at > lastJobTime(s) - 1 && (srv.items.length > turns || (s.id !== busyId && srv.updated_at > lastJobTime(s)))) {
      next.push(toSession(srv, s));
      changed = true;
    } else next.push(s);
  }
  for (const srv of h.sessions) {
    // Phiên máy này vừa tạo, chưa kịp gắn mã: chờ lần đồng bộ sau
    if (seen.has(srv.job_id) || (busyId && !prev.find((s) => s.id === busyId)?.bhldJobId)) continue;
    next.push(toSession(srv));
    changed = true;
  }
  return changed ? next.sort((a, b) => b.createdAt - a.createdAt) : prev;
}
