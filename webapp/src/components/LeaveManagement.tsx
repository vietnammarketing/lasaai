import React, { useMemo, useState } from 'react';
import { exportCsv, statusTone } from '../data/centerLasaData';
import { createLeaveApi, decideLeaveApi, deleteLeaveApi } from '../services/api';
import type { LeaveRequest, UserAccount } from '../types/api';
import { DEPARTMENTS, DEPARTMENT_META } from './AccountModals';

const LEAVE_TYPES = [
  'Nghỉ phép năm',
  'Xin về sớm / Đi muộn',
  'Nghỉ ốm',
  'Nghỉ việc riêng',
  'Nghỉ không lương',
  'Công tác / Làm từ xa',
];

const TIME_PRESETS = [
  { label: '☀️ Cả ngày (08:00–17:30)', start: '08:00', end: '17:30', sameDay: false },
  { label: '🌅 Buổi sáng (08:00–12:00)', start: '08:00', end: '12:00', sameDay: true },
  { label: '🌇 Buổi chiều (13:30–17:30)', start: '13:30', end: '17:30', sameDay: true },
  { label: '🏃 Về sớm (15:30–17:30)', start: '15:30', end: '17:30', sameDay: true },
];

export function canApproveLeaves(user: UserAccount | null): boolean {
  if (!user) return false;
  return (
    user.role === 'admin' ||
    user.department === 'Ban giám đốc' ||
    user.allowed_modules.includes('board')
  );
}

function todayIso(): string {
  const d = new Date();
  const y = d.getFullYear();
  const m = String(d.getMonth() + 1).padStart(2, '0');
  const day = String(d.getDate()).padStart(2, '0');
  return `${y}-${m}-${day}`;
}

function fmtDateVi(iso: string): string {
  if (!iso || !iso.includes('-')) return iso || '—';
  const [y, m, d] = iso.split('-');
  return `${d}/${m}/${y}`;
}

function toMinutes(hhmm: string): number {
  const [h, m] = (hhmm || '08:00').split(':').map(Number);
  return (h || 0) * 60 + (m || 0);
}

function workMinutesInRange(startM: number, endM: number): number {
  if (endM <= startM) return 0;
  const lunchStart = 12 * 60;
  const lunchEnd = 13 * 60 + 30;
  const overlap = Math.max(0, Math.min(endM, lunchEnd) - Math.max(startM, lunchStart));
  const net = endM - startM - overlap;
  return net > 0 ? net : endM - startM;
}

function calcLeaveDuration(
  startDate: string,
  startTime: string,
  endDate: string,
  endTime: string,
): { valid: boolean; label: string } {
  if (!startDate || !endDate || !startTime || !endTime) {
    return { valid: false, label: 'Chưa hợp lệ' };
  }
  const s = new Date(`${startDate}T${startTime}:00`);
  const e = new Date(`${endDate}T${endTime}:00`);
  if (Number.isNaN(s.getTime()) || Number.isNaN(e.getTime()) || e <= s) {
    return { valid: false, label: 'Thời gian kết thúc phải sau thời gian bắt đầu' };
  }
  const sm = toMinutes(startTime);
  const em = toMinutes(endTime);
  if (startDate === endDate) {
    const mins = workMinutesInRange(sm, em);
    const hours = Math.round((mins / 60) * 100) / 100;
    const hStr = `${hours} giờ`;
    if (hours >= 7.5) return { valid: true, label: `1 ngày (${hStr})` };
    if (hours >= 3.5 && hours <= 4.5) return { valid: true, label: `0.5 ngày (${hStr})` };
    return { valid: true, label: hStr };
  }
  const dayStart = new Date(`${startDate}T00:00:00`);
  const dayEnd = new Date(`${endDate}T00:00:00`);
  const dayDiff = Math.round((dayEnd.getTime() - dayStart.getTime()) / (24 * 3600 * 1000));
  const firstMins = sm < 17 * 60 + 30 ? workMinutesInRange(sm, 17 * 60 + 30) : 0;
  const lastMins = em > 8 * 60 ? workMinutesInRange(8 * 60, em) : 0;
  const middleMins = Math.max(0, dayDiff - 1) * 8 * 60;
  const totalHours = Math.round(((firstMins + middleMins + lastMins) / 60) * 100) / 100;
  const days = Math.round((totalHours / 8) * 100) / 100 || dayDiff + 1;
  return { valid: true, label: `${days} ngày` };
}

function formatLeaveRange(
  startDate: string,
  startTime: string,
  endDate: string,
  endTime: string,
): string {
  const st = startTime || '08:00';
  const et = endTime || '17:30';
  if (startDate === endDate) {
    return `${fmtDateVi(startDate)} • ${st} – ${et}`;
  }
  return `${st} ${fmtDateVi(startDate)} → ${et} ${fmtDateVi(endDate)}`;
}

interface LeaveManagementCardProps {
  currentUser: UserAccount;
  leaves: LeaveRequest[];
  loading?: boolean;
  mode?: 'full' | 'board_pending' | 'my_leaves';
  onLeavesChanged: (next: LeaveRequest[]) => void;
  onReload?: () => void;
  onToast: (msg: string) => void;
  onLogActivity: (text: string, icon?: string) => void;
}

export const LeaveManagementCard: React.FC<LeaveManagementCardProps> = ({
  currentUser,
  leaves,
  loading = false,
  mode = 'full',
  onLeavesChanged,
  onReload,
  onToast,
  onLogActivity,
}) => {
  const isApprover = canApproveLeaves(currentUser);
  const canSeeDepartments =
    mode !== 'my_leaves' &&
    (isApprover ||
      currentUser.department === 'Nhân sự' ||
      currentUser.allowed_modules.includes('hr'));

  const [deptFilter, setDeptFilter] = useState<string>('ALL');
  const [statusFilter, setStatusFilter] = useState<string>(
    mode === 'board_pending' ? 'Chờ duyệt' : 'ALL',
  );
  const [search, setSearch] = useState('');

  // Modal tạo đơn nghỉ (KHÔNG nhập tên nhân viên — tự lấy tài khoản đang đăng nhập)
  const [createOpen, setCreateOpen] = useState(false);
  const [leaveType, setLeaveType] = useState(LEAVE_TYPES[0]);
  const [startDate, setStartDate] = useState(() => todayIso());
  const [startTime, setStartTime] = useState('08:00');
  const [endDate, setEndDate] = useState(() => todayIso());
  const [endTime, setEndTime] = useState('17:30');
  const [reason, setReason] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [formErr, setFormErr] = useState('');

  // Modal từ chối đơn (cho Ban giám đốc ghi rõ lý do)
  const [rejectTarget, setRejectTarget] = useState<LeaveRequest | null>(null);
  const [rejectNote, setRejectNote] = useState('');
  const [decidingId, setDecidingId] = useState<number | null>(null);

  const previewDuration = calcLeaveDuration(startDate, startTime, endDate, endTime);

  const baseLeaves = useMemo(() => {
    if (mode === 'my_leaves') {
      return leaves.filter((l) => l.user_id === currentUser.id);
    }
    return leaves;
  }, [leaves, mode, currentUser.id]);

  const filtered = useMemo(() => {
    return baseLeaves.filter((l) => {
      if (deptFilter !== 'ALL' && l.department !== deptFilter) return false;
      if (statusFilter !== 'ALL' && l.status !== statusFilter) return false;
      if (search.trim()) {
        const hay = `${l.full_name} ${l.username} ${l.department} ${l.leave_type} ${l.reason}`
          .toLowerCase();
        if (!hay.includes(search.trim().toLowerCase())) return false;
      }
      return true;
    });
  }, [baseLeaves, deptFilter, statusFilter, search]);

  const pendingCount = baseLeaves.filter((l) => l.status === 'Chờ duyệt').length;

  const openCreate = () => {
    const today = todayIso();
    setLeaveType(LEAVE_TYPES[0]);
    setStartDate(today);
    setStartTime('08:00');
    setEndDate(today);
    setEndTime('17:30');
    setReason('');
    setFormErr('');
    setCreateOpen(true);
  };

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!previewDuration.valid) {
      setFormErr('Thời gian kết thúc phải sau thời gian bắt đầu.');
      return;
    }
    setFormErr('');
    setSubmitting(true);
    try {
      const created = await createLeaveApi({
        leave_type: leaveType,
        start_date: startDate,
        start_time: startTime,
        end_date: endDate,
        end_time: endTime,
        reason: reason.trim(),
      });
      onLeavesChanged([created, ...leaves]);
      onLogActivity(
        `${created.full_name} (${created.department}) gửi đơn ${created.leave_type} (${formatLeaveRange(
          created.start_date,
          created.start_time,
          created.end_date,
          created.end_time,
        )})`,
        '📅',
      );
      onToast('Đã gửi đơn nghỉ phép lên Ban giám đốc phê duyệt');
      setCreateOpen(false);
    } catch (err: any) {
      setFormErr(err?.message || 'Không thể gửi đơn nghỉ phép.');
    } finally {
      setSubmitting(false);
    }
  };

  const handleDecision = async (
    item: LeaveRequest,
    status: 'Đã duyệt' | 'Từ chối',
    note = '',
  ) => {
    setDecidingId(item.id);
    try {
      const updated = await decideLeaveApi(item.id, status, note);
      onLeavesChanged(leaves.map((x) => (x.id === updated.id ? updated : x)));
      onLogActivity(
        `Ban giám đốc ${status.toLowerCase()} đơn nghỉ của ${item.full_name} (${fmtDateVi(
          item.start_date,
        )} – ${fmtDateVi(item.end_date)})`,
        status === 'Đã duyệt' ? '✅' : '❌',
      );
      onToast(`Đã ${status.toLowerCase()} đơn nghỉ của ${item.full_name}`);
      setRejectTarget(null);
      setRejectNote('');
    } catch (err: any) {
      onToast(err?.message || 'Không thể cập nhật trạng thái đơn nghỉ.');
    } finally {
      setDecidingId(null);
    }
  };

  const handleDelete = async (item: LeaveRequest) => {
    try {
      await deleteLeaveApi(item.id);
      onLeavesChanged(leaves.filter((x) => x.id !== item.id));
      onLogActivity(`Hủy đơn nghỉ phép của ${item.full_name}`, '🗑️');
      onToast('Đã hủy đơn nghỉ phép');
    } catch (err: any) {
      onToast(err?.message || 'Không thể hủy đơn nghỉ phép.');
    }
  };

  const heading =
    mode === 'board_pending'
      ? `📅 Đơn nghỉ phép trình Ban giám đốc phê duyệt (${pendingCount} chờ duyệt)`
      : mode === 'my_leaves'
      ? `📅 Đơn nghỉ phép của tôi (${baseLeaves.length})`
      : `📅 Quản lý Đơn nghỉ phép (${baseLeaves.length})`;

  return (
    <div className="card">
      <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
        <div>
          <h2 className="font-bold">{heading}</h2>
          <p className="text-xs text-slate-500">
            {isApprover
              ? 'Nhân viên tự tạo đơn nghỉ theo tài khoản đăng nhập • Ban giám đốc trực tiếp phê duyệt hoặc từ chối.'
              : 'Đơn nghỉ tự động gắn với tài khoản đăng nhập của bạn và gửi trực tiếp lên Ban giám đốc phê duyệt.'}
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          {mode !== 'my_leaves' && (
            <input
              type="search"
              className="field"
              placeholder="Tìm nhân viên, phòng ban..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
          )}
          {onReload && (
            <button type="button" className="ghost" onClick={onReload}>
              ↻ Làm mới
            </button>
          )}
          {mode === 'full' && (
            <button
              type="button"
              className="ghost"
              onClick={() =>
                exportCsv(
                  'don_nghi_phep',
                  [
                    'Nhân viên',
                    'Phòng ban',
                    'Loại nghỉ',
                    'Bắt đầu',
                    'Kết thúc',
                    'Thời lượng',
                    'Lý do',
                    'Trạng thái',
                    'Người duyệt',
                  ],
                  filtered.map((l) => [
                    l.full_name,
                    l.department,
                    l.leave_type,
                    `${l.start_date} ${l.start_time || '08:00'}`,
                    `${l.end_date} ${l.end_time || '17:30'}`,
                    l.duration_label || `${l.days} ngày`,
                    l.reason,
                    l.status,
                    l.approver_name || '',
                  ]),
                )
              }
            >
              ⬇ Xuất CSV
            </button>
          )}
          {mode !== 'board_pending' && (
            <button type="button" className="btn" onClick={openCreate}>
              + Tạo đơn nghỉ phép
            </button>
          )}
        </div>
      </div>

      {/* Bộ lọc Trạng thái & Phòng ban */}
      <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
        <div className="flex flex-wrap items-center gap-1.5">
          {(['ALL', 'Chờ duyệt', 'Đã duyệt', 'Từ chối'] as const).map((st) => {
            const cnt =
              st === 'ALL'
                ? baseLeaves.length
                : baseLeaves.filter((l) => l.status === st).length;
            return (
              <button
                key={st}
                type="button"
                className={statusFilter === st ? 'btn !py-1 text-xs' : 'ghost !py-1 text-xs'}
                onClick={() => setStatusFilter(st)}
              >
                {st === 'ALL' ? 'Tất cả' : st} ({cnt})
              </button>
            );
          })}
        </div>

        {canSeeDepartments && (
          <select
            className="field !py-1 text-xs"
            value={deptFilter}
            onChange={(e) => setDeptFilter(e.target.value)}
            aria-label="Lọc theo phòng ban"
          >
            <option value="ALL">🏢 Tất cả phòng ban</option>
            {DEPARTMENTS.map((d) => (
              <option key={d} value={d}>
                {DEPARTMENT_META[d]?.icon || '🏢'} {d}
              </option>
            ))}
          </select>
        )}
      </div>

      <div className="overflow-x-auto">
        <table className="w-full text-[13px]">
          <thead>
            <tr>
              <th className="th">Nhân viên &amp; Phòng ban</th>
              <th className="th">Loại nghỉ</th>
              <th className="th">Thời gian nghỉ (Ngày &amp; Giờ)</th>
              <th className="th">Lý do</th>
              <th className="th">Trạng thái duyệt</th>
              <th className="th text-right">Thao tác</th>
            </tr>
          </thead>
          <tbody>
            {loading ? (
              <tr>
                <td className="td text-center text-slate-500" colSpan={6}>
                  Đang tải danh sách đơn nghỉ phép...
                </td>
              </tr>
            ) : filtered.length === 0 ? (
              <tr>
                <td className="td text-center text-slate-500" colSpan={6}>
                  {statusFilter === 'Chờ duyệt'
                    ? 'Hiện không có đơn nghỉ phép nào đang chờ Ban giám đốc duyệt'
                    : 'Chưa có đơn nghỉ phép nào'}
                </td>
              </tr>
            ) : (
              filtered.map((item) => {
                const isOwn = item.user_id === currentUser.id;
                const isPending = item.status === 'Chờ duyệt';
                const deptIcon = DEPARTMENT_META[item.department]?.icon || '🏢';
                return (
                  <tr key={item.id} className="hover:bg-slate-50">
                    <td className="td">
                      <div className="font-semibold">
                        {item.full_name}{' '}
                        <span className="text-xs font-normal text-slate-500">
                          (@{item.username})
                        </span>
                      </div>
                      <div className="text-xs text-slate-500">
                        {deptIcon} {item.department}
                        {item.title ? ` • ${item.title}` : ''}
                      </div>
                    </td>
                    <td className="td font-medium">{item.leave_type}</td>
                    <td className="td">
                      <div className="font-semibold text-ink">
                        {formatLeaveRange(
                          item.start_date,
                          item.start_time,
                          item.end_date,
                          item.end_time,
                        )}
                      </div>
                      <div className="text-xs text-slate-500">
                        {item.duration_label || `${item.days} ngày`}
                      </div>
                    </td>
                    <td className="td !whitespace-normal" style={{ maxWidth: 260 }}>
                      {item.reason}
                    </td>
                    <td className="td">
                      <div className="flex flex-col gap-1">
                        <span
                          className={`inline-block w-fit rounded-full px-2.5 py-0.5 text-xs font-medium ${statusTone(
                            item.status,
                          )}`}
                        >
                          {item.status}
                        </span>
                        {item.approver_name && (
                          <span className="text-[11px] text-slate-500">
                            Ban GĐ: <b>{item.approver_name}</b>
                            {item.decision_note ? ` — "${item.decision_note}"` : ''}
                          </span>
                        )}
                      </div>
                    </td>
                    <td className="td text-right">
                      <div className="flex flex-wrap justify-end gap-1.5">
                        {isApprover && isPending && (
                          <>
                            <button
                              type="button"
                              className="btn !px-2.5 !py-1 text-xs"
                              disabled={decidingId === item.id}
                              onClick={() => handleDecision(item, 'Đã duyệt', 'Đồng ý phê duyệt')}
                            >
                              ✅ Duyệt
                            </button>
                            <button
                              type="button"
                              className="ghost !px-2.5 !py-1 text-xs text-red-500"
                              disabled={decidingId === item.id}
                              onClick={() => {
                                setRejectTarget(item);
                                setRejectNote('');
                              }}
                            >
                              ❌ Từ chối
                            </button>
                          </>
                        )}
                        {(isOwn && isPending) || isApprover ? (
                          <button
                            type="button"
                            className="px-2 text-xs text-red-500"
                            onClick={() => handleDelete(item)}
                          >
                            {isOwn && isPending ? 'Hủy đơn' : 'Xóa'}
                          </button>
                        ) : (
                          <span className="text-xs text-slate-400">—</span>
                        )}
                      </div>
                    </td>
                  </tr>
                );
              })
            )}
          </tbody>
        </table>
      </div>

      {/* Modal Tạo đơn nghỉ phép (tự động lấy tài khoản đăng nhập, chọn Ngày bắt đầu – Ngày kết thúc) */}
      {createOpen && (
        <div
          className="fixed inset-0 z-50 grid place-items-center overflow-y-auto bg-black/50 p-4"
          onClick={() => setCreateOpen(false)}
        >
          <div
            className="w-[94vw] max-w-lg rounded-2xl bg-white p-6 text-ink shadow-xl"
            onClick={(e) => e.stopPropagation()}
          >
            <form className="grid gap-3" onSubmit={handleCreate}>
              <h2 className="text-lg font-bold">📅 Tạo đơn xin nghỉ phép</h2>

              {/* Thông tin người tạo lấy mặc định từ tài khoản đăng nhập — không cần nhập tay */}
              <div
                className="rounded-xl border border-slate-200 p-3 text-sm"
                style={{ background: '#f8fafc' }}
              >
                <div className="text-xs font-semibold text-slate-500">
                  Người tạo đơn (tự động theo tài khoản đăng nhập)
                </div>
                <div className="mt-1 font-bold text-ink">
                  👤 {currentUser.full_name}{' '}
                  <span className="font-normal text-slate-500">(@{currentUser.username})</span>
                </div>
                <div className="text-xs text-slate-600">
                  {DEPARTMENT_META[currentUser.department]?.icon || '🏢'} Phòng{' '}
                  <b>{currentUser.department || 'Kinh doanh'}</b>
                  {currentUser.title ? ` • ${currentUser.title}` : ''}
                </div>
              </div>

              <label className="grid gap-1 text-sm font-medium">
                Loại nghỉ
                <select
                  className="field"
                  value={leaveType}
                  onChange={(e) => setLeaveType(e.target.value)}
                >
                  {LEAVE_TYPES.map((t) => (
                    <option key={t} value={t}>
                      {t}
                    </option>
                  ))}
                </select>
              </label>

              {/* Chọn nhanh khung giờ phổ biến */}
              <div className="grid gap-1.5">
                <span className="text-xs font-semibold text-slate-500">
                  Chọn nhanh khung giờ (buổi sáng / buổi chiều / về sớm):
                </span>
                <div className="flex flex-wrap gap-1.5">
                  {TIME_PRESETS.map((p) => {
                    const isActive =
                      startTime === p.start &&
                      endTime === p.end &&
                      (!p.sameDay || startDate === endDate);
                    return (
                      <button
                        key={p.label}
                        type="button"
                        className={isActive ? 'btn !px-2.5 !py-1 text-xs' : 'ghost !px-2.5 !py-1 text-xs'}
                        onClick={() => {
                          setStartTime(p.start);
                          setEndTime(p.end);
                          if (p.sameDay) setEndDate(startDate);
                          if (p.label.includes('Về sớm')) {
                            setLeaveType('Xin về sớm / Đi muộn');
                          }
                        }}
                      >
                        {p.label}
                      </button>
                    );
                  })}
                </div>
              </div>

              <div className="grid gap-3 sm:grid-cols-2">
                <div className="grid gap-1 text-sm font-medium">
                  <span>Bắt đầu (Ngày &amp; Giờ)</span>
                  <div className="flex gap-1.5">
                    <input
                      type="date"
                      required
                      className="field flex-1"
                      value={startDate}
                      onChange={(e) => {
                        const nextStart = e.target.value;
                        setStartDate(nextStart);
                        if (endDate < nextStart) setEndDate(nextStart);
                      }}
                    />
                    <input
                      type="time"
                      required
                      className="field"
                      style={{ width: 108 }}
                      value={startTime}
                      onChange={(e) => setStartTime(e.target.value)}
                    />
                  </div>
                </div>

                <div className="grid gap-1 text-sm font-medium">
                  <span>Kết thúc (Ngày &amp; Giờ)</span>
                  <div className="flex gap-1.5">
                    <input
                      type="date"
                      required
                      min={startDate}
                      className="field flex-1"
                      value={endDate}
                      onChange={(e) => setEndDate(e.target.value)}
                    />
                    <input
                      type="time"
                      required
                      className="field"
                      style={{ width: 108 }}
                      value={endTime}
                      onChange={(e) => setEndTime(e.target.value)}
                    />
                  </div>
                </div>
              </div>

              <div
                className="flex flex-wrap items-center justify-between gap-2 rounded-lg px-3 py-2 text-xs font-semibold"
                style={{
                  background: previewDuration.valid ? '#eff6ff' : '#fef2f2',
                  color: previewDuration.valid ? '#1d4ed8' : '#b91c1c',
                }}
              >
                <span>
                  🗓️ {formatLeaveRange(startDate, startTime, endDate, endTime)}
                </span>
                <span>Tổng: {previewDuration.label}</span>
              </div>

              <label className="grid gap-1 text-sm font-medium">
                Lý do nghỉ
                <textarea
                  required
                  rows={3}
                  placeholder="Nhập lý do xin nghỉ / về sớm và thông tin bàn giao công việc (nếu có)..."
                  className="field"
                  value={reason}
                  onChange={(e) => setReason(e.target.value)}
                />
              </label>

              <p className="text-xs text-slate-500">
                👔 Sau khi gửi, đơn sẽ chuyển đến <b>Ban giám đốc</b> để xem xét phê duyệt.
              </p>

              {formErr && <div className="login-error">⚠️ {formErr}</div>}

              <div className="mt-1 flex justify-end gap-2">
                <button type="button" className="ghost" onClick={() => setCreateOpen(false)}>
                  Hủy
                </button>
                <button type="submit" className="btn" disabled={submitting || !previewDuration.valid}>
                  {submitting ? 'Đang gửi đơn...' : 'Gửi đơn lên Ban giám đốc'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Modal Ban giám đốc nhập lý do từ chối */}
      {rejectTarget && (
        <div
          className="fixed inset-0 z-50 grid place-items-center bg-black/50 p-4"
          onClick={() => setRejectTarget(null)}
        >
          <div
            className="w-[92vw] max-w-md rounded-2xl bg-white p-6 text-ink shadow-xl"
            onClick={(e) => e.stopPropagation()}
          >
            <form
              className="grid gap-3"
              onSubmit={(e) => {
                e.preventDefault();
                handleDecision(rejectTarget, 'Từ chối', rejectNote || 'Chưa được phê duyệt');
              }}
            >
              <h2 className="text-lg font-bold">❌ Từ chối đơn nghỉ phép</h2>
              <p className="text-sm text-slate-600">
                Nhân viên: <b>{rejectTarget.full_name}</b> ({rejectTarget.department}) •{' '}
                {formatLeaveRange(
                  rejectTarget.start_date,
                  rejectTarget.start_time,
                  rejectTarget.end_date,
                  rejectTarget.end_time,
                )}{' '}
                ({rejectTarget.duration_label || `${rejectTarget.days} ngày`})
              </p>
              <label className="grid gap-1 text-sm font-medium">
                Ghi chú / Lý do từ chối
                <input
                  autoFocus
                  placeholder="Ví dụ: Đang cao điểm dự án, đề nghị dời lịch..."
                  className="field"
                  value={rejectNote}
                  onChange={(e) => setRejectNote(e.target.value)}
                />
              </label>
              <div className="mt-1 flex justify-end gap-2">
                <button type="button" className="ghost" onClick={() => setRejectTarget(null)}>
                  Hủy
                </button>
                <button
                  type="submit"
                  className="btn"
                  style={{ background: '#dc2626' }}
                  disabled={decidingId === rejectTarget.id}
                >
                  Xác nhận từ chối
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};

/* ================= MODAL ĐƠN NGHỈ PHÉP CÁ NHÂN (MỌI NHÂN VIÊN ĐỀU MỞ ĐƯỢC) ================= */
export const MyLeaveModal: React.FC<{
  open: boolean;
  onClose: () => void;
  currentUser: UserAccount;
  leaves: LeaveRequest[];
  loading?: boolean;
  onLeavesChanged: (next: LeaveRequest[]) => void;
  onReload?: () => void;
  onToast: (msg: string) => void;
  onLogActivity: (text: string, icon?: string) => void;
}> = ({
  open,
  onClose,
  currentUser,
  leaves,
  loading,
  onLeavesChanged,
  onReload,
  onToast,
  onLogActivity,
}) => {
  if (!open) return null;
  return (
    <div
      className="fixed inset-0 z-50 grid place-items-center overflow-y-auto bg-black/50 p-4"
      onClick={onClose}
    >
      <div
        className="w-[96vw] max-w-4xl rounded-2xl bg-white p-4 text-ink shadow-xl sm:p-5"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="mb-2 flex items-center justify-between">
          <span className="text-sm font-bold text-slate-600">
            Cổng nghỉ phép cá nhân • {currentUser.full_name} ({currentUser.department})
          </span>
          <button type="button" className="ghost !py-1 text-xs" onClick={onClose}>
            ✕ Đóng
          </button>
        </div>
        <LeaveManagementCard
          currentUser={currentUser}
          leaves={leaves}
          loading={loading}
          mode="my_leaves"
          onLeavesChanged={onLeavesChanged}
          onReload={onReload}
          onToast={onToast}
          onLogActivity={onLogActivity}
        />
      </div>
    </div>
  );
};
