import React, { useEffect, useState } from 'react';
import { exportCsv, statusTone, vnd } from '../data/centerLasaData';
import {
  changePasswordApi,
  createUserApi,
  deleteUserApi,
  fetchResetRequestsApi,
  fetchUsersApi,
  updateUserApi,
} from '../services/api';
import type { PasswordResetInfo, UserAccount, UserRole } from '../types/api';

export interface ModuleOption {
  key: string;
  icon: string;
  name: string;
}

export const DEPARTMENTS = [
  'Ban giám đốc',
  'Kinh doanh',
  'Kế toán',
  'Kho',
  'Nhân sự',
  'Marketing',
  'Kỹ thuật / IT',
];

export const DEPARTMENT_META: Record<
  string,
  { icon: string; desc: string; isApprover?: boolean }
> = {
  'Ban giám đốc': {
    icon: '👔',
    desc: 'Điều hành & phê duyệt đơn nghỉ phép, đề xuất',
    isApprover: true,
  },
  'Kinh doanh': { icon: '📊', desc: 'Khách hàng, đơn hàng & Báo giá AI' },
  'Kế toán': { icon: '🪙', desc: 'Thu chi, công nợ & dòng tiền' },
  Kho: { icon: '📦', desc: 'Tồn kho, nhập xuất hàng hóa' },
  'Nhân sự': { icon: '👥', desc: 'Hồ sơ nhân viên, tài khoản & hành chính' },
  Marketing: { icon: '📣', desc: 'Chiến dịch & khách hàng tiềm năng' },
  'Kỹ thuật / IT': { icon: '💻', desc: 'Vận hành hệ thống & hạ tầng' },
};

const EMPLOYMENT_STATUSES = ['Đang làm', 'Thử việc', 'Nghỉ việc'];

const DEPT_DEFAULT_MODULES: Record<string, { role: UserRole; modules: string[] }> = {
  'Ban giám đốc': {
    role: 'admin',
    modules: [
      'overview',
      'board',
      'business',
      'accounting',
      'warehouse',
      'hr',
      'marketing',
      'reports',
      'settings',
    ],
  },
  'Kinh doanh': { role: 'staff', modules: ['overview', 'business'] },
  'Kế toán': { role: 'manager', modules: ['overview', 'accounting', 'reports'] },
  Kho: { role: 'staff', modules: ['overview', 'warehouse', 'reports'] },
  'Nhân sự': { role: 'manager', modules: ['overview', 'hr', 'reports'] },
  Marketing: { role: 'staff', modules: ['overview', 'marketing', 'reports'] },
  'Kỹ thuật / IT': { role: 'staff', modules: ['overview', 'settings', 'reports'] },
};

const ROLE_LABELS: Record<UserRole, string> = {
  admin: 'Quản trị',
  manager: 'Quản lý',
  staff: 'Nhân viên',
};

/* ================= CHANGE OWN PASSWORD MODAL ================= */
export const ChangePasswordModal: React.FC<{
  open: boolean;
  onClose: () => void;
  onSuccess: (msg: string) => void;
}> = ({ open, onClose, onSuccess }) => {
  const [currentPass, setCurrentPass] = useState('');
  const [newPass, setNewPass] = useState('');
  const [confirmPass, setConfirmPass] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    if (open) {
      setCurrentPass('');
      setNewPass('');
      setConfirmPass('');
      setError('');
    }
  }, [open]);

  if (!open) return null;

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (newPass.length < 6) {
      setError('Mật khẩu mới phải có ít nhất 6 ký tự.');
      return;
    }
    if (newPass !== confirmPass) {
      setError('Mật khẩu xác nhận không khớp.');
      return;
    }
    setError('');
    setLoading(true);
    try {
      const res = await changePasswordApi(currentPass, newPass);
      onSuccess(res.message || 'Đã đổi mật khẩu thành công');
      onClose();
    } catch (err: any) {
      setError(err?.message || 'Không thể đổi mật khẩu.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div
      className="fixed inset-0 z-50 grid place-items-center bg-black/50 p-4"
      onClick={onClose}
    >
      <div
        className="w-[92vw] max-w-md rounded-2xl bg-white p-6 text-ink shadow-xl"
        onClick={(e) => e.stopPropagation()}
      >
        <form className="grid gap-3" onSubmit={handleSubmit}>
          <h2 className="text-lg font-bold">🔑 Đổi mật khẩu tài khoản</h2>

          <label className="grid gap-1 text-sm font-medium">
            Mật khẩu hiện tại
            <input
              type="password"
              required
              autoFocus
              className="field"
              value={currentPass}
              onChange={(e) => setCurrentPass(e.target.value)}
            />
          </label>

          <label className="grid gap-1 text-sm font-medium">
            Mật khẩu mới (tối thiểu 6 ký tự)
            <input
              type="password"
              required
              minLength={6}
              className="field"
              value={newPass}
              onChange={(e) => setNewPass(e.target.value)}
            />
          </label>

          <label className="grid gap-1 text-sm font-medium">
            Nhập lại mật khẩu mới
            <input
              type="password"
              required
              minLength={6}
              className="field"
              value={confirmPass}
              onChange={(e) => setConfirmPass(e.target.value)}
            />
          </label>

          {error && <div className="login-error">⚠️ {error}</div>}

          <div className="mt-1 flex justify-end gap-2">
            <button type="button" className="ghost" onClick={onClose}>
              Hủy
            </button>
            <button type="submit" className="btn" disabled={loading}>
              {loading ? 'Đang lưu...' : 'Cập nhật mật khẩu'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

/* ================= UNIFIED EMPLOYEE + ACCOUNT & RBAC MANAGEMENT ================= */
export const UserManagementCard: React.FC<{
  currentUser: UserAccount;
  allModules: ModuleOption[];
  onUsersSynced?: (users: UserAccount[]) => void;
  onCurrentUserUpdated: (u: UserAccount) => void;
  onToast: (msg: string) => void;
  onLogActivity: (text: string, icon?: string) => void;
}> = ({
  currentUser,
  allModules,
  onUsersSynced,
  onCurrentUserUpdated,
  onToast,
  onLogActivity,
}) => {
  const [users, setUsers] = useState<UserAccount[]>([]);
  const [resetRequests, setResetRequests] = useState<PasswordResetInfo[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');
  const [deptFilter, setDeptFilter] = useState<string>('ALL');
  const [confirmDelId, setConfirmDelId] = useState<number | null>(null);

  const [modalOpen, setModalOpen] = useState(false);
  const [editingUser, setEditingUser] = useState<UserAccount | null>(null);

  // Form fields (HR + Account unified)
  const [username, setUsername] = useState('');
  const [fullName, setFullName] = useState('');
  const [department, setDepartment] = useState('Kinh doanh');
  const [title, setTitle] = useState('');
  const [salary, setSalary] = useState<number>(18000000);
  const [employmentStatus, setEmploymentStatus] = useState('Đang làm');
  const [crmAccount, setCrmAccount] = useState('');
  const [phone, setPhone] = useState('');
  const [email, setEmail] = useState('');
  const [role, setRole] = useState<UserRole>('staff');
  const [isActive, setIsActive] = useState(true);
  const [password, setPassword] = useState('');
  const [selectedModules, setSelectedModules] = useState<string[]>([
    'overview',
    'business',
  ]);
  const [formError, setFormError] = useState('');
  const [saving, setSaving] = useState(false);

  const isAdmin = currentUser.role === 'admin';

  const loadUsers = async () => {
    setLoading(true);
    try {
      const [list, resets] = await Promise.all([
        fetchUsersApi(),
        isAdmin ? fetchResetRequestsApi().catch(() => []) : Promise.resolve([]),
      ]);
      setUsers(list);
      setResetRequests(resets);
      onUsersSynced?.(list);
    } catch (err: any) {
      onToast(err?.message || 'Không tải được danh sách nhân viên');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadUsers();
  }, []);

  const openCreateModal = () => {
    setEditingUser(null);
    setUsername('');
    setFullName('');
    setDepartment('Kinh doanh');
    setTitle('Chuyên viên Kinh doanh');
    setSalary(18000000);
    setEmploymentStatus('Đang làm');
    setCrmAccount('');
    setPhone('');
    setEmail('');
    setRole('staff');
    setIsActive(true);
    setPassword('');
    setSelectedModules(['overview', 'business']);
    setFormError('');
    setModalOpen(true);
  };

  const openEditModal = (u: UserAccount) => {
    setEditingUser(u);
    setUsername(u.username);
    setFullName(u.full_name);
    setDepartment(u.department || 'Kinh doanh');
    setTitle(u.title);
    setSalary(u.salary || 0);
    setEmploymentStatus(u.employment_status || 'Đang làm');
    setCrmAccount(u.crm_account || '');
    setPhone(u.phone || '');
    setEmail(u.email);
    setRole(u.role);
    setIsActive(u.is_active);
    setPassword('');
    setSelectedModules(u.allowed_modules);
    setFormError('');
    setModalOpen(true);
  };

  const handleDepartmentChange = (dept: string) => {
    setDepartment(dept);
    // Khi tạo mới nhân viên, tự gợi ý phân quyền module phù hợp theo phòng ban
    if (!editingUser && DEPT_DEFAULT_MODULES[dept]) {
      setRole(DEPT_DEFAULT_MODULES[dept].role);
      setSelectedModules(DEPT_DEFAULT_MODULES[dept].modules);
    }
  };

  const handleEmploymentStatusChange = (nextStatus: string) => {
    setEmploymentStatus(nextStatus);
    if (nextStatus === 'Nghỉ việc') {
      setIsActive(false);
    } else if (!editingUser) {
      setIsActive(true);
    }
  };

  const toggleModule = (modKey: string) => {
    if (role === 'admin') return;
    setSelectedModules((prev) =>
      prev.includes(modKey) ? prev.filter((m) => m !== modKey) : [...prev, modKey],
    );
  };

  const handleRoleChange = (nextRole: UserRole) => {
    setRole(nextRole);
    if (nextRole === 'admin') {
      setSelectedModules(allModules.map((m) => m.key));
    }
  };

  const handleSaveUser = async (e: React.FormEvent) => {
    e.preventDefault();
    setFormError('');
    const effectiveMods =
      role === 'admin'
        ? allModules.map((m) => m.key)
        : selectedModules.length > 0
        ? selectedModules
        : ['overview'];

    setSaving(true);
    try {
      if (!editingUser) {
        const created = await createUserApi({
          username: username.trim(),
          email: email.trim(),
          full_name: fullName.trim(),
          title: title.trim(),
          department,
          salary: Number(salary || 0),
          employment_status: employmentStatus,
          crm_account: crmAccount.trim(),
          phone: phone.trim(),
          role,
          password,
          allowed_modules: effectiveMods,
          is_active: employmentStatus === 'Nghỉ việc' ? false : isActive,
        });
        const nextList = [...users, created];
        setUsers(nextList);
        onUsersSynced?.(nextList);
        onLogActivity(
          `Thêm nhân viên ${created.full_name} (@${created.username} • ${created.department})`,
          '👤',
        );
        onToast(`Đã thêm nhân viên & cấp tài khoản @${created.username}`);
      } else {
        const updated = await updateUserApi(editingUser.id, {
          email: email.trim(),
          full_name: fullName.trim(),
          title: title.trim(),
          department,
          salary: Number(salary || 0),
          employment_status: employmentStatus,
          crm_account: crmAccount.trim(),
          phone: phone.trim(),
          role,
          allowed_modules: effectiveMods,
          is_active: employmentStatus === 'Nghỉ việc' ? false : isActive,
          new_password: password.trim() || null,
        });
        const nextList = users.map((x) => (x.id === updated.id ? updated : x));
        setUsers(nextList);
        onUsersSynced?.(nextList);
        if (updated.id === currentUser.id) {
          onCurrentUserUpdated(updated);
        }
        onLogActivity(
          `Cập nhật nhân sự & quyền tài khoản ${updated.full_name} (@${updated.username})`,
          '🛡️',
        );
        onToast(`Đã cập nhật ${updated.full_name}`);
      }
      setModalOpen(false);
    } catch (err: any) {
      setFormError(err?.message || 'Không thể lưu thông tin nhân viên.');
    } finally {
      setSaving(false);
    }
  };

  const handleDeleteUser = async (u: UserAccount) => {
    try {
      await deleteUserApi(u.id);
      const nextList = users.filter((x) => x.id !== u.id);
      setUsers(nextList);
      onUsersSynced?.(nextList);
      onLogActivity(`Xóa nhân viên & tài khoản @${u.username}`, '🗑️');
      onToast(`Đã xóa nhân viên @${u.username}`);
    } catch (err: any) {
      onToast(err?.message || 'Không thể xóa nhân viên');
    }
  };

  const filtered = users.filter((u) => {
    const matchDept = deptFilter === 'ALL' || (u.department || 'Kinh doanh') === deptFilter;
    const matchQuery = `${u.username} ${u.full_name} ${u.email} ${u.department} ${u.title} ${u.employment_status}`
      .toLowerCase()
      .includes(search.toLowerCase());
    return matchDept && matchQuery;
  });

  // Gom nhóm nhân sự theo thứ tự phòng ban chuẩn (Ban giám đốc trên cùng -> các phòng ban khác)
  const groupedDepts = (() => {
    const order = [...DEPARTMENTS];
    filtered.forEach((u) => {
      const d = u.department || 'Khác';
      if (!order.includes(d)) order.push(d);
    });
    return order
      .map((dept) => {
        const members = filtered.filter((u) => (u.department || 'Khác') === dept);
        const activePayroll = members
          .filter((u) => u.employment_status !== 'Nghỉ việc')
          .reduce((acc, u) => acc + (u.salary || 0), 0);
        return { dept, members, activePayroll };
      })
      .filter((g) => g.members.length > 0);
  })();

  const modMap = Object.fromEntries(allModules.map((m) => [m.key, m]));

  return (
    <div className="card">
      <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
        <div>
          <h2 className="font-bold">👥 Danh sách Nhân viên &amp; Phân quyền Tài khoản ({users.length})</h2>
          <p className="text-xs text-slate-500">
            Quản lý tập trung hồ sơ nhân sự, lương, tài khoản đăng nhập và quyền truy cập từng phân hệ.
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          <input
            type="search"
            className="field"
            placeholder="Tìm nhân viên, phòng ban..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
          <button
            type="button"
            className="ghost"
            onClick={() =>
              exportCsv(
                'nhan_vien_tai_khoan',
                ['Họ tên', 'Phòng ban', 'Chức vụ', 'Lương', 'Trạng thái', 'Tài khoản', 'Email', 'Vai trò'],
                users.map((u) => [
                  u.full_name,
                  u.department,
                  u.title,
                  u.salary,
                  u.employment_status,
                  u.username,
                  u.email,
                  ROLE_LABELS[u.role] || u.role,
                ]),
              )
            }
          >
            ⬇ Xuất CSV
          </button>
          {isAdmin && (
            <button type="button" className="btn" onClick={openCreateModal}>
              + Thêm nhân viên &amp; tài khoản
            </button>
          )}
        </div>
      </div>

      {isAdmin && resetRequests.length > 0 && (
        <div
          className="mb-3 rounded-xl border border-slate-200 p-3 text-sm"
          style={{ background: '#fffbeb', borderColor: '#fde68a' }}
        >
          <div className="mb-2 flex items-center justify-between gap-2">
            <span className="font-bold text-amber-700">
              🔑 Yêu cầu Quên mật khẩu đang chờ cấp mã OTP ({resetRequests.length})
            </span>
            <button type="button" className="ghost !py-1 text-xs" onClick={loadUsers}>
              ↻ Làm mới
            </button>
          </div>
          <div className="space-y-1">
            {resetRequests.map((req) => (
              <div
                key={req.id}
                className="flex flex-wrap items-center justify-between gap-2 rounded-lg bg-white px-3 py-2 text-xs"
              >
                <span>
                  <b>{req.full_name}</b> (@{req.username} • {req.email}) — còn{' '}
                  <b>{req.expires_in_minutes} phút</b>
                </span>
                <div className="flex items-center gap-2">
                  <span className="code-pill font-bold text-brand">{req.code}</span>
                  <button
                    type="button"
                    className="ghost !py-1 text-xs"
                    onClick={() => {
                      navigator.clipboard?.writeText(req.code);
                      onToast(`Đã sao chép mã OTP ${req.code} cho @${req.username}`);
                    }}
                  >
                    📋 Copy mã
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Bộ lọc nhanh theo Phòng ban */}
      <div className="mb-3 flex flex-wrap items-center gap-1.5">
        <button
          type="button"
          className={deptFilter === 'ALL' ? 'btn !py-1 text-xs' : 'ghost !py-1 text-xs'}
          onClick={() => setDeptFilter('ALL')}
        >
          🏢 Tất cả phòng ban ({users.length})
        </button>
        {DEPARTMENTS.map((dept) => {
          const count = users.filter((u) => (u.department || 'Kinh doanh') === dept).length;
          const meta = DEPARTMENT_META[dept];
          return (
            <button
              key={dept}
              type="button"
              className={deptFilter === dept ? 'btn !py-1 text-xs' : 'ghost !py-1 text-xs'}
              onClick={() => setDeptFilter(dept)}
            >
              {meta?.icon || '🏢'} {dept} ({count})
            </button>
          );
        })}
      </div>

      <div className="overflow-x-auto">
        <table className="w-full text-[13px]">
          <thead>
            <tr>
              <th className="th">Nhân viên</th>
              <th className="th">Chức vụ</th>
              <th className="th">Lương</th>
              <th className="th">Tài khoản</th>
              <th className="th">Quyền Module</th>
              <th className="th">Trạng thái</th>
              {isAdmin && <th className="th text-right">Thao tác</th>}
            </tr>
          </thead>
          <tbody>
            {loading ? (
              <tr>
                <td className="td text-center text-slate-500" colSpan={isAdmin ? 7 : 6}>
                  Đang tải danh sách nhân sự...
                </td>
              </tr>
            ) : groupedDepts.length === 0 ? (
              <tr>
                <td className="td text-center text-slate-500" colSpan={isAdmin ? 7 : 6}>
                  Không tìm thấy nhân viên phù hợp trong phòng ban này
                </td>
              </tr>
            ) : (
              groupedDepts.map((group) => {
                const meta = DEPARTMENT_META[group.dept];
                return (
                  <React.Fragment key={group.dept}>
                    <tr style={{ background: meta?.isApprover ? '#eff6ff' : '#f8fafc' }}>
                      <td
                        className="td !py-2"
                        colSpan={isAdmin ? 7 : 6}
                        style={{ borderTop: '1px solid #e2e8f0' }}
                      >
                        <div className="flex flex-wrap items-center justify-between gap-2">
                          <div className="flex flex-wrap items-center gap-2">
                            <span className="font-bold text-ink">
                              {meta?.icon || '🏢'} Phòng {group.dept}
                            </span>
                            <span className="rounded-full bg-white px-2 py-0.5 text-xs font-semibold text-slate-600">
                              {group.members.length} nhân sự
                            </span>
                            {meta?.isApprover && (
                              <span className="rounded-full bg-blue-100 px-2 py-0.5 text-xs font-semibold text-blue-700">
                                👑 Cấp phê duyệt đơn nghỉ &amp; đề xuất
                              </span>
                            )}
                            {meta?.desc && (
                              <span className="text-xs text-slate-500">— {meta.desc}</span>
                            )}
                          </div>
                          <span className="text-xs font-semibold text-slate-600">
                            Quỹ lương phòng: <b className="text-brand">{vnd(group.activePayroll)}</b>
                          </span>
                        </div>
                      </td>
                    </tr>
                    {group.members.map((u) => {
                      const isFull = u.role === 'admin' || u.allowed_modules.length >= allModules.length;
                      return (
                        <tr key={u.id} className="hover:bg-slate-50">
                          <td className="td">
                            <div className="font-semibold">{u.full_name}</div>
                            <div className="text-xs text-slate-500">{u.email}</div>
                          </td>
                          <td className="td">
                            <span className="text-slate-700">{u.title || '—'}</span>
                          </td>
                          <td className="td font-semibold">{vnd(u.salary || 0)}</td>
                          <td className="td">
                            <div className="font-semibold text-brand">
                              @{u.username}{' '}
                              <span className="text-[11px] font-medium text-slate-500">
                                ({ROLE_LABELS[u.role] || u.role})
                              </span>
                            </div>
                            {u.crm_account && (
                              <div className="text-[11px] text-slate-500">
                                🔗 CRM: {u.crm_account}
                              </div>
                            )}
                          </td>
                          <td className="td !whitespace-normal">
                            {isFull ? (
                              <span className="mod-chip full">
                                ✅ Toàn quyền ({allModules.length}/{allModules.length})
                              </span>
                            ) : (
                              <div className="flex flex-wrap gap-1">
                                {u.allowed_modules.map((mk) => {
                                  const info = modMap[mk];
                                  return info ? (
                                    <span key={mk} className="mod-chip">
                                      {info.icon} {info.name}
                                    </span>
                                  ) : null;
                                })}
                              </div>
                            )}
                          </td>
                          <td className="td">
                            <div className="flex flex-col gap-1">
                              <span
                                className={`inline-block w-fit rounded-full px-2.5 py-0.5 text-xs font-medium ${statusTone(
                                  u.employment_status || 'Đang làm',
                                )}`}
                              >
                                {u.employment_status || 'Đang làm'}
                              </span>
                              {!u.is_active && (
                                <span className="text-[11px] font-semibold text-red-500">
                                  🔒 Đã khóa đăng nhập
                                </span>
                              )}
                            </div>
                          </td>
                          {isAdmin && (
                            <td className="td text-right">
                              <button
                                type="button"
                                className="px-2 font-semibold text-brand"
                                onClick={() => openEditModal(u)}
                              >
                                Sửa / Phân quyền
                              </button>
                              {u.id !== currentUser.id && (
                                <button
                                  type="button"
                                  className="px-2 text-red-500"
                                  onClick={() => {
                                    if (confirmDelId === u.id) {
                                      setConfirmDelId(null);
                                      handleDeleteUser(u);
                                    } else {
                                      setConfirmDelId(u.id);
                                      setTimeout(() => {
                                        setConfirmDelId((cur) => (cur === u.id ? null : cur));
                                      }, 3000);
                                    }
                                  }}
                                >
                                  {confirmDelId === u.id ? 'Xác nhận xóa?' : 'Xóa'}
                                </button>
                              )}
                            </td>
                          )}
                        </tr>
                      );
                    })}
                  </React.Fragment>
                );
              })
            )}
          </tbody>
        </table>
      </div>

      {modalOpen && (
        <div
          className="fixed inset-0 z-50 grid place-items-center overflow-y-auto bg-black/50 p-4"
          onClick={() => setModalOpen(false)}
        >
          <div
            className="w-[94vw] max-w-2xl rounded-2xl bg-white p-6 text-ink shadow-xl"
            onClick={(e) => e.stopPropagation()}
          >
            <form className="grid gap-3" onSubmit={handleSaveUser}>
              <h2 className="text-lg font-bold">
                {editingUser
                  ? `Cập nhật Nhân viên & Tài khoản: ${editingUser.full_name} (@${editingUser.username})`
                  : 'Thêm Nhân viên & Cấp tài khoản mới'}
              </h2>

              <div className="grid gap-3 sm:grid-cols-2">
                <label className="grid gap-1 text-sm font-medium">
                  Họ và tên
                  <input
                    required
                    placeholder="Nguyễn Văn A"
                    className="field"
                    value={fullName}
                    onChange={(e) => setFullName(e.target.value)}
                  />
                </label>

                <label className="grid gap-1 text-sm font-medium">
                  Phòng ban
                  <select
                    className="field"
                    value={department}
                    onChange={(e) => handleDepartmentChange(e.target.value)}
                  >
                    {DEPARTMENTS.map((d) => (
                      <option key={d} value={d}>
                        {d}
                      </option>
                    ))}
                  </select>
                </label>

                <label className="grid gap-1 text-sm font-medium">
                  Chức vụ
                  <input
                    placeholder="Chuyên viên Kinh doanh"
                    className="field"
                    value={title}
                    onChange={(e) => setTitle(e.target.value)}
                  />
                </label>

                <label className="grid gap-1 text-sm font-medium">
                  Lương tháng (VNĐ)
                  <input
                    type="number"
                    min={0}
                    step={500000}
                    className="field"
                    value={salary}
                    onChange={(e) => setSalary(Number(e.target.value))}
                  />
                </label>

                <label className="grid gap-1 text-sm font-medium">
                  Tên đăng nhập
                  <input
                    required
                    disabled={Boolean(editingUser)}
                    placeholder="vd: sale02"
                    className="field"
                    value={username}
                    onChange={(e) => setUsername(e.target.value)}
                  />
                </label>

                <label className="grid gap-1 text-sm font-medium">
                  Email
                  <input
                    type="email"
                    required
                    placeholder="sale02@lasa.vn"
                    className="field"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                  />
                </label>

                <label className="grid gap-1 text-sm font-medium">
                  Tài khoản AMIS CRM riêng
                  <input
                    placeholder="vd: maianh@lasa.vn (để trống = lấy theo Email)"
                    className="field"
                    value={crmAccount}
                    onChange={(e) => setCrmAccount(e.target.value)}
                  />
                </label>

                <label className="grid gap-1 text-sm font-medium">
                  Số điện thoại (in trên báo giá)
                  <input
                    placeholder="vd: 0988 123 456"
                    className="field"
                    value={phone}
                    onChange={(e) => setPhone(e.target.value)}
                  />
                </label>

                <label className="grid gap-1 text-sm font-medium">
                  Trạng thái làm việc
                  <select
                    className="field"
                    disabled={editingUser?.id === currentUser.id}
                    value={employmentStatus}
                    onChange={(e) => handleEmploymentStatusChange(e.target.value)}
                  >
                    {EMPLOYMENT_STATUSES.map((st) => (
                      <option key={st} value={st}>
                        {st}
                      </option>
                    ))}
                  </select>
                </label>

                <label className="grid gap-1 text-sm font-medium">
                  Vai trò tài khoản
                  <select
                    className="field"
                    disabled={editingUser?.id === currentUser.id}
                    value={role}
                    onChange={(e) => handleRoleChange(e.target.value as UserRole)}
                  >
                    <option value="staff">Nhân viên (Theo module chỉ định)</option>
                    <option value="manager">Quản lý (Theo module chỉ định)</option>
                    <option value="admin">Quản trị (Toàn quyền tất cả module)</option>
                  </select>
                </label>

                <label className="grid gap-1 text-sm font-medium sm:col-span-2">
                  {editingUser
                    ? 'Đặt lại mật khẩu mới (bỏ trống nếu giữ nguyên mật khẩu cũ)'
                    : 'Mật khẩu khởi tạo'}
                  <input
                    type="password"
                    required={!editingUser}
                    minLength={6}
                    placeholder={
                      editingUser ? 'Nhập để cấp mật khẩu mới...' : 'Tối thiểu 6 ký tự'
                    }
                    className="field"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                  />
                </label>
              </div>

              <div className="rbac-box">
                <div className="mb-2 flex flex-wrap items-center justify-between gap-2">
                  <span className="text-sm font-bold">
                    Phân quyền Module được phép truy cập (
                    {role === 'admin' ? allModules.length : selectedModules.length}/
                    {allModules.length})
                  </span>
                </div>

                <div className="rbac-grid">
                  {allModules.map((m) => {
                    const checked = role === 'admin' || selectedModules.includes(m.key);
                    return (
                      <label
                        key={m.key}
                        className={`rbac-check-item ${checked ? 'checked' : ''} ${
                          role === 'admin' ? 'locked' : ''
                        }`}
                      >
                        <input
                          type="checkbox"
                          checked={checked}
                          disabled={role === 'admin'}
                          onChange={() => toggleModule(m.key)}
                        />
                        <span>
                          {m.icon} {m.name}
                        </span>
                      </label>
                    );
                  })}
                </div>
              </div>

              {employmentStatus === 'Nghỉ việc' ? (
                <div className="login-error">
                  🔒 Nhân viên ở trạng thái <b>Nghỉ việc</b> sẽ tự động bị khóa đăng nhập và đăng
                  xuất khỏi mọi thiết bị.
                </div>
              ) : (
                <label className="flex items-center gap-2 text-sm font-medium">
                  <input
                    type="checkbox"
                    checked={isActive}
                    disabled={editingUser?.id === currentUser.id}
                    onChange={(e) => setIsActive(e.target.checked)}
                  />
                  Cho phép tài khoản đăng nhập hệ thống
                </label>
              )}

              {formError && <div className="login-error">⚠️ {formError}</div>}

              <div className="mt-1 flex justify-end gap-2">
                <button type="button" className="ghost" onClick={() => setModalOpen(false)}>
                  Hủy
                </button>
                <button type="submit" className="btn" disabled={saving}>
                  {saving
                    ? 'Đang lưu...'
                    : editingUser
                    ? 'Lưu nhân sự & phân quyền'
                    : 'Thêm nhân viên & cấp tài khoản'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};
