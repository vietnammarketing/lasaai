import React, { useEffect, useRef, useState } from 'react';
import {
  cancelBhldJob,
  createBhldJob,
  fetchBhldHistory,
  hideBhldJob,
  fetchBusinessSkillsApi,
  getBhldJob,
  replyBhldJob,
  uploadBhldFile,
} from '../services/api';
import type {
  AttachedFile,
  BhldHandover,
  BhldJob,
  BusinessSkillInfo,
  ChatMessage,
  ChatSession,
  CrmSessionStatus,
  UserAccount,
} from '../types/api';
import { EMPTY_HANDOVER } from './Bhld';
import { Composer } from './Composer';
import { MessageList } from './MessageList';

import { DEFAULT_SKILL_ID, isCodexFirst, keepPerSkill, mergeHistory } from '../services/chatHistory';

const STORAGE_KEY = 'lasaai_webapp_sessions_v1';

interface AiQuoteWorkspaceProps {
  currentUser: UserAccount;
  crmStatus: CrmSessionStatus | null;
  onOpenCrmModal: () => void;
  aiProvider: string;
  adminUrl: string;
  onLogActivity: (text: string, icon?: string) => void;
  onToast: (msg: string) => void;
  selectedSkillId?: string;
  onSelectSkillId?: (id: string) => void;
}

const QUOTE_TYPES = [
  { id: 'lasa-bao-gia-khach-le', title: 'Khách lẻ · Giá gồm VAT và Zalo', icon: '🛍️' },
  { id: 'lasa-bao-gia-khach-truc-tiep', title: 'Khách trực tiếp · SDTT', icon: '🏢' },
  { id: 'lasa-bao-gia-khach-thuong-mai', title: 'Khách thương mại', icon: '🤝' },
];
// Mẫu prompt chuẩn hiện mờ khi ô nhập trống: Tab để điền, Tab tiếp để nhảy qua từng ô <...>.
// Chỉ các ý bắt buộc theo skill; ý tùy chọn nằm ở PROMPT_HINTS bên dưới ô chat.
const quoteTemplate = (customer: string) =>
  [`Khách hàng: <${customer}>`, 'Hàng hóa:', '- <mã hoặc tên hàng, màu>, size <cỡ>, <số lượng + ĐVT>'].join('\n');
const PROMPT_TEMPLATES: Record<string, string> = {
  'lasa-bao-gia-khach-truc-tiep': quoteTemplate('tên công ty hoặc MST'),
  'lasa-bao-gia-khach-thuong-mai': quoteTemplate('tên công ty hoặc MST'),
  'lasa-bao-gia-khach-le': quoteTemplate('tên khách'),
  'lasa-len-don-ban-tieu-chuan': ['Khách hàng: <tên hoặc mã khách>', 'Kho xuất: <HCM / HN / KA>', 'Hàng hóa:',
    '- <mã hoặc tên hàng, màu>, size <cỡ>, <số lượng + ĐVT>'].join('\n'),
};
const PROMPT_HINTS: Record<string, string> = {
  'lasa-bao-gia-khach-truc-tiep': 'nơi giao, ngày cần hàng, giá riêng đã chốt',
  'lasa-bao-gia-khach-thuong-mai': 'nơi giao, ngày cần hàng, giá thương mại đã duyệt',
  'lasa-bao-gia-khach-le': 'nơi giao, phí giao đã chốt',
  'lasa-len-don-ban-tieu-chuan': 'đơn giá đã chốt, hạn giao, cách giao, người nhận, SĐT, địa chỉ',
};
const FALLBACK_SKILLS: BusinessSkillInfo[] = [
  {
    id: 'lasa-bao-gia-khach-truc-tiep',
    title: 'Báo giá Khách trực tiếp (SDTT)',
    category: '1. Báo giá',
    icon: '🏢',
    description:
      'Tra giá, tồn kho và lập báo giá Excel chuẩn LASA cho khách sử dụng trực tiếp (doanh nghiệp mua trang bị cho nhân sự).',
    references: [],
    assets: [],
  },
];

export const AiQuoteWorkspace: React.FC<AiQuoteWorkspaceProps> = ({
  currentUser,
  crmStatus,
  onOpenCrmModal,
  onLogActivity,
  onToast,
  selectedSkillId: externalSkillId,
  onSelectSkillId,
}) => {
  const [subTab, setSubTab] = useState<number>(0);
  const modeModule = 'bhld' as const;
  const [skills, setSkills] = useState<BusinessSkillInfo[]>(FALLBACK_SKILLS);
  const [internalSkillId, setInternalSkillId] = useState<string>(
    externalSkillId || 'lasa-bao-gia-khach-truc-tiep',
  );
  const selectedSkillId = externalSkillId || internalSkillId;
  const setSelectedSkillId = (id: string) => {
    setInternalSkillId(id);
    onSelectSkillId?.(id);
  };

  useEffect(() => {
    fetchBusinessSkillsApi()
      .then((list) => {
        if (list.length > 0) setSkills(list);
      })
      .catch(() => {});
  }, []);

  const currentSkill =
    skills.find((s) => s.id === selectedSkillId) || QUOTE_TYPES.find(s => s.id === selectedSkillId) || skills[0] || FALLBACK_SKILLS[0];

  const defaultHandover = (): BhldHandover => ({
    ...EMPTY_HANDOVER,
    quoter: currentUser.phone
      ? `${currentUser.full_name} (${currentUser.phone})`
      : currentUser.full_name,
  });

  // Bản lưu tạm trong trình duyệt, tách theo tài khoản; bản chính nằm trên máy chủ
  const storageKey = `${STORAGE_KEY}_u${currentUser.id}`;
  const [sessions, setSessions] = useState<ChatSession[]>(() => {
    try {
      const own = localStorage.getItem(storageKey);
      const legacy = own ? null : localStorage.getItem(STORAGE_KEY);
      if (legacy) {
        localStorage.setItem(storageKey, legacy);
        localStorage.removeItem(STORAGE_KEY);
      }
      return (JSON.parse(own || legacy || '[]') as ChatSession[]).map((s) =>
        s.module === 'bhld' && !s.skillId ? { ...s, skillId: DEFAULT_SKILL_ID } : s,
      );
    } catch {
      return [];
    }
  });
  const [activeSessionId, setActiveSessionId] = useState<string | null>(null);
  const [inputValue, setInputValue] = useState('');
  const [attachedFiles, setAttachedFiles] = useState<AttachedFile[]>([]);
  const [isSending, setIsGenerating] = useState(false);

  const abortRef = useRef<AbortController | null>(null);
  const sendingRef = useRef(false); // đang gửi, chưa có mã phiên từ máy chủ
  const bottomRef = useRef<HTMLDivElement | null>(null);
  const prevExternalSkillRef = useRef<string | undefined>(externalSkillId);

  useEffect(() => {
    if (externalSkillId && externalSkillId !== prevExternalSkillRef.current) {
      prevExternalSkillRef.current = externalSkillId;
      setInternalSkillId(externalSkillId);
      setIsGenerating(false);
      setActiveSessionId(null);
      setSubTab(0);
    }
  }, [externalSkillId]);

  useEffect(() => {
    try {
      localStorage.setItem(storageKey, JSON.stringify(keepPerSkill(sessions)));
    } catch {
      // Trình duyệt hết chỗ: không sao, lịch sử vẫn có trên máy chủ
    }
  }, [sessions, storageKey]);

  const activeSession = sessions.find((s) => s.id === activeSessionId) || null;
  const activeMessages: ChatMessage[] =
    activeSession && (activeSession.module || 'quote') === modeModule
      ? activeSession.messages
      : [];

  // Poll BHLĐ job while queued or running
  const activeBhldMsg = [...activeMessages]
    .reverse()
    .find(
      (m): m is Extract<ChatMessage, { role: 'bot' }> =>
        m.role === 'bot' &&
        Boolean(m.bhld && (m.bhld.status === 'queued' || m.bhld.status === 'running')),
    );

  // Đang chạy có thể do máy khác gửi, hoặc do vừa tải lại trang
  const isGenerating = isSending || Boolean(activeBhldMsg);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [activeMessages.length, isGenerating]);

  // Đồng bộ lịch sử với máy chủ: khi mở app, khi quay lại tab, và mỗi 10 giây
  const busyRef = useRef<string | null>(null);
  busyRef.current = isGenerating ? activeSessionId : null;
  useEffect(() => {
    let cursor = 0;
    let stopped = false;
    let loading = false;
    const sync = async () => {
      if (loading || document.hidden || sendingRef.current) return;
      loading = true;
      try {
        const h = await fetchBhldHistory(cursor);
        if (stopped || sendingRef.current) return;
        setSessions((prev) => mergeHistory(prev, h, busyRef.current));
        cursor = h.cursor;
      } catch {
        // mất mạng: thử lại lần sau
      } finally {
        loading = false;
      }
    };
    sync();
    const timer = window.setInterval(sync, 10000);
    document.addEventListener('visibilitychange', sync);
    return () => {
      stopped = true;
      window.clearInterval(timer);
      document.removeEventListener('visibilitychange', sync);
    };
  }, [currentUser.id]);

  useEffect(() => {
    if (!activeBhldMsg?.bhld || !activeSessionId) return;
    const jobId = activeBhldMsg.bhld.id;
    const msgId = activeBhldMsg.id;
    const sessId = activeSessionId;

    const timer = window.setInterval(async () => {
      try {
        const updated = await getBhldJob(jobId);
        setSessions((prev) =>
          prev.map((s) =>
            s.id !== sessId
              ? s
              : {
                  ...s,
                  messages: s.messages.map((m) =>
                    m.id === msgId && m.role === 'bot' ? { ...m, bhld: updated } : m,
                  ),
                },
          ),
        );
        if (updated.status !== 'queued' && updated.status !== 'running') {
          setIsGenerating(false);
          if (updated.status === 'done') {
            const result = updated.result;
            const label = result?.quote_number
              ? `Đã lưu báo giá ${result.quote_number}`
              : `Đã xử lý · ${currentSkill.title}`;
            onLogActivity(label, currentSkill.icon);
            onToast(label);
          }
        }
      } catch {
        // tiếp tục chờ lần poll kế tiếp
      }
    }, 2000);

    return () => window.clearInterval(timer);
  }, [activeBhldMsg?.id, activeBhldMsg?.bhld?.id, activeBhldMsg?.bhld?.status, activeSessionId]);

  const handleAddFile = (file: File) => {
    const item: AttachedFile = {
      name: file.name,
      size: file.size,
      textContent: '',
      rawFile: file,
    };
    if (file.type.startsWith('text/') || /\.(txt|csv|md|json)$/i.test(file.name)) {
      const reader = new FileReader();
      reader.onload = () => {
        item.textContent = String(reader.result || '');
      };
      reader.readAsText(file);
    }
    setAttachedFiles((prev) => [...prev, item]);
  };

  const handleRemoveFile = (idx: number) => {
    setAttachedFiles((prev) => prev.filter((_, i) => i !== idx));
  };

  const handleNewSession = (targetTab?: number) => {
    if (isGenerating && abortRef.current) {
      abortRef.current.abort();
    }
    setActiveSessionId(null);
    setInputValue('');
    setAttachedFiles([]);
    if (typeof targetTab === 'number') setSubTab(targetTab);
  };

  const handleStop = async () => {
    if (modeModule === 'bhld' && activeBhldMsg?.bhld) {
      try {
        const cancelled = await cancelBhldJob(activeBhldMsg.bhld.id);
        setSessions((prev) =>
          prev.map((s) =>
            s.id !== activeSessionId
              ? s
              : {
                  ...s,
                  messages: s.messages.map((m) =>
                    m.id === activeBhldMsg.id && m.role === 'bot' ? { ...m, bhld: cancelled } : m,
                  ),
                },
          ),
        );
      } catch {}
      setIsGenerating(false);
    } else {
      abortRef.current?.abort();
    }
  };

  const handleZaloSent = (messageId: string, contact: string) => {
    setSessions((prev) =>
      prev.map((s) =>
        s.id !== activeSessionId
          ? s
          : {
              ...s,
              messages: s.messages.map((m) =>
                m.id === messageId && m.role === 'bot' && m.data
                  ? {
                      ...m,
                      data: { ...m.data, zalo_sent: true, zalo_contact: contact },
                    }
                  : m,
              ),
            },
      ),
    );
    onLogActivity(`Đã gửi báo giá qua Zalo cho ${contact}`, '📱');
    onToast(`Đã gửi báo giá qua Zalo cho ${contact}`);
  };

  const executeSend = async (overrideText?: string) => {
    const rawText = (overrideText !== undefined ? overrideText : inputValue).trim();
    if (!rawText && attachedFiles.length === 0) return;

    let payloadMessage = rawText;
    const fileNames = attachedFiles.map((f) => f.name);
    const extraTexts = attachedFiles
      .filter((f) => f.textContent)
      .map((f) => `\n[Nội dung tệp ${f.name}]:\n${f.textContent}`);
    if (extraTexts.length > 0) {
      payloadMessage += '\n' + extraTexts.join('\n');
    }

    const displayUserText = rawText || `Đã đính kèm ${fileNames.join(', ')}`;
    const userMsg: ChatMessage = {
      id: `u_${Date.now()}`,
      role: 'user',
      text: displayUserText,
      files: fileNames,
    };

    const currentValidSession =
      activeSession && activeSession.skillId === selectedSkillId && activeSession.module === modeModule ? activeSession : null;
    let targetSessionId = currentValidSession?.id || null;

    if (!targetSessionId) {
      targetSessionId = `lasa_${Date.now()}`;
      const newSess: ChatSession = {
        id: targetSessionId,
        title: displayUserText.split('\n')[0].slice(0, 48),
        createdAt: Date.now(),
        module: modeModule,
        skillId: selectedSkillId,
        messages: [userMsg],
      };
      setSessions((prev) => [newSess, ...prev]);
      setActiveSessionId(targetSessionId);
    } else {
      setSessions((prev) =>
        prev.map((s) =>
          s.id === targetSessionId ? { ...s, messages: [...s.messages, userMsg] } : s,
        ),
      );
    }

    const filesToUpload = [...attachedFiles];
    setInputValue('');
    setAttachedFiles([]);
    setIsGenerating(true);

    // ── Nhánh 1: Báo giá BHLĐ (LASA) ──
    if (modeModule === 'bhld') {
      sendingRef.current = true;
      try {
        const uploadedPaths: string[] = [];
        for (const af of filesToUpload) {
          if (af.rawFile) {
            const up = await uploadBhldFile(af.rawFile);
            uploadedPaths.push(up.path);
          }
        }
        const effectivePrompt =
          rawText ||
          (uploadedPaths.length > 0
            ? `Đây là tệp đính kèm (${fileNames.join(', ')}). Hãy xử lý theo kỹ năng ${currentSkill.title}.`
            : payloadMessage);

        const existingJobId = currentValidSession?.bhldJobId;
        const job: BhldJob = existingJobId
          ? await replyBhldJob(existingJobId, effectivePrompt, uploadedPaths)
          : await createBhldJob(effectivePrompt, defaultHandover(), uploadedPaths, selectedSkillId);

        const botMsg: ChatMessage = {
          id: `bhld_${Date.now()}`,
          role: 'bot',
          bhld: job,
        };
        setSessions((prev) =>
          prev.map((s) =>
            s.id === targetSessionId
              ? { ...s, bhldJobId: job.id, messages: [...s.messages, botMsg] }
              : s,
          ),
        );
        // Từ đây trạng thái đang chạy lấy theo chính phiên đó
        setIsGenerating(false);
      } catch (err: any) {
        const errMsg: ChatMessage = {
          id: `e_${Date.now()}`,
          role: 'bot',
          errorText: `❌ ${err?.message || 'Không thể khởi tạo phiên làm việc'}`,
        };
        setSessions((prev) =>
          prev.map((s) =>
            s.id === targetSessionId ? { ...s, messages: [...s.messages, errMsg] } : s,
          ),
        );
        setIsGenerating(false);
      } finally {
        sendingRef.current = false;
      }
    }
  };

  // Lịch sử của riêng skill đang mở
  const bhldSessions = sessions.filter(
    (s) => s.module === 'bhld' && (s.skillId || DEFAULT_SKILL_ID) === selectedSkillId,
  );

  // Sub-tab 1: Lịch sử phiên
  if (subTab === 1) {
    return (
      <div className="card">
        <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
          <div className="flex items-center gap-2">
            <button type="button" className="ghost !py-1.5 text-xs" onClick={() => setSubTab(0)}>
              ← Quay lại chat
            </button>
            <h2 className="font-bold">🗂️ Lịch sử · {currentSkill.title} ({bhldSessions.length})</h2>
          </div>
          <button type="button" className="btn !py-1.5 text-xs" onClick={() => handleNewSession(0)}>
            + Phiên mới
          </button>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-[13px]">
            <thead>
              <tr>
                <th className="th">Tiêu đề yêu cầu</th>
                <th className="th">Thời gian</th>
                <th className="th">Số lượt</th>
                <th className="th text-right">Thao tác</th>
              </tr>
            </thead>
            <tbody>
              {bhldSessions.length === 0 ? (
                <tr>
                  <td className="td text-center text-slate-500" colSpan={4}>
                    Chưa có phiên nào của {currentSkill.title}
                  </td>
                </tr>
              ) : (
                bhldSessions.map((s) => (
                  <tr key={s.id} className="hover:bg-slate-50">
                    <td className="td font-semibold">{s.title}</td>
                    <td className="td">{new Date(s.createdAt).toLocaleString('vi-VN')}</td>
                    <td className="td">{s.messages.length} lượt</td>
                    <td className="td text-right">
                      <button
                        type="button"
                        className="px-2 font-semibold text-brand"
                        onClick={() => {
                          setActiveSessionId(s.id);
                          if (s.skillId) {
                            prevExternalSkillRef.current = s.skillId;
                            setSelectedSkillId(s.skillId);
                          }
                          setSubTab(0);
                        }}
                      >
                        Mở lại
                      </button>
                      <button
                        type="button"
                        className="px-2 text-red-500"
                        onClick={async () => {
                          try {
                            if (s.bhldJobId) await hideBhldJob(s.bhldJobId);
                          } catch (err: any) {
                            // Phiên cũ máy chủ không còn giữ thì chỉ xóa trên máy này
                            if (!/không tìm thấy/i.test(err?.message || '')) {
                              onToast(`Chưa xóa được: ${err?.message || 'lỗi kết nối'}`);
                              return;
                            }
                          }
                          setSessions((prev) => prev.filter((x) => x.id !== s.id));
                          if (activeSessionId === s.id) setActiveSessionId(null);
                          onToast('Đã xóa phiên báo giá');
                        }}
                      >
                        Xóa
                      </button>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>
    );
  }

  const isEmptyState = activeMessages.length === 0 && !isGenerating;

  // Tạo gợi ý mờ (ghost text) thông minh cho ô chat — bấm Tab để nhận ngay và sửa nếu cần
  const ghostSuggestion = (() => {
    if (isGenerating) return '';
    if (activeMessages.length === 0) return PROMPT_TEMPLATES[selectedSkillId] || '';
    for (let i = activeMessages.length - 1; i >= 0; i -= 1) {
      const m = activeMessages[i];
      if (m.role !== 'bot' || !m.bhld?.result) continue;
      const res = m.bhld.result;
      // Codex tự gợi ý câu tiếp theo, kể cả khi đang hỏi hoặc đã xuất file
      if (isCodexFirst(selectedSkillId)) return res.suggested_reply?.trim() || '';
      if (res.status !== 'done' || res.pending?.length || res.questions?.length || res.files?.length) return '';
      return res.suggested_reply?.trim() || '';

    }
    return '';
  })();

  return (
    <div className="card ai-workspace-card">
      {/* Thanh công cụ gọn: tiêu đề ngắn (khi đang chat) + Lịch sử + Phiên mới */}
      <div className="ai-card-topbar">
        <div className="flex items-center gap-2 text-sm font-bold text-ink">
          {QUOTE_TYPES.some(q => q.id === selectedSkillId) ? (
            <select aria-label="Nhóm khách báo giá" className="quote-type-picker"
              value={selectedSkillId} disabled={isGenerating}
              onChange={e => {
                setActiveSessionId(null);
                setSelectedSkillId(e.target.value);
              }}>
              {QUOTE_TYPES.map(q => <option key={q.id} value={q.id}>{q.title}</option>)}
            </select>
          ) : !isEmptyState && <span>{currentSkill.icon} {currentSkill.title}</span>}
        </div>
        <div className="flex items-center gap-2">
          <button
            type="button"
            className="ghost !py-1.5 text-xs"
            onClick={() => setSubTab(1)}
          >
            🗂️ Lịch sử{bhldSessions.length > 0 ? ` (${bhldSessions.length})` : ''}
          </button>
          <button type="button" className="btn !py-1.5 text-xs" onClick={() => handleNewSession()}>
            + Phiên mới
          </button>
        </div>
      </div>

      <div className={`ai-workspace-body ${isEmptyState ? 'is-empty' : ''}`}>
        {isEmptyState ? (
          <>
            <div className="empty-hero" style={{ marginBottom: 16 }}>
              <h1>
                {currentSkill.icon} {currentSkill.title}
              </h1>
            </div>
            {!crmStatus?.connected && (
              <div style={{ width: '100%', maxWidth: 820, marginBottom: 12 }}>
                <div
                  className="flex flex-wrap items-center justify-between gap-2 rounded-xl border px-3 py-2 text-xs"
                  style={{ background: '#fffbeb', borderColor: '#fde68a' }}
                >
                  <span className="font-semibold text-amber-700">
                    {crmStatus?.login_in_progress
                      ? '⏳ Đang chờ bạn đăng nhập AMIS CRM trên cửa sổ vừa mở...'
                      : `⚠️ AMIS CRM chưa kết nối (${crmStatus?.crm_account || currentUser.email})`}
                  </span>
                  <button
                    type="button"
                    className="btn !px-2.5 !py-1 text-xs"
                    onClick={onOpenCrmModal}
                  >
                    🔐 Kết nối AMIS CRM
                  </button>
                </div>
              </div>
            )}
          </>
        ) : (
          <MessageList
            messages={activeMessages}
            isGenerating={isGenerating}
            bottomRef={bottomRef}
            onZaloSent={handleZaloSent}
            hideThinking={modeModule === 'bhld'}
          />
        )}

        <Composer
          key={selectedSkillId + (activeSessionId ?? "")}
          value={inputValue}
          onChange={setInputValue}
          attachedFiles={attachedFiles}
          onAddFile={handleAddFile}
          onRemoveFile={handleRemoveFile}
          isGenerating={isGenerating}
          onSend={executeSend}
          onStop={handleStop}
          placeholder={`Nhập yêu cầu ${currentSkill.title.toLowerCase()} hoặc đính kèm file...`}
          ghostSuggestion={ghostSuggestion}
        />
        {activeMessages.length === 0 && PROMPT_HINTS[selectedSkillId] && (
          <p className="composer-hint">
            Có thì ghi thêm: {PROMPT_HINTS[selectedSkillId]}. Thêm dòng hàng: Shift + Enter.
          </p>
        )}
      </div>
    </div>
  );
};
