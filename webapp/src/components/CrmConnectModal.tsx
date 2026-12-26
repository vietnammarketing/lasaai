import React, { useEffect, useState } from 'react';
import {
  connectCrmApi,
  connectCrmManualApi,
  disconnectCrmApi,
  fetchCrmStatusApi,
  submitCrmOtpApi,
} from '../services/api';
import type { CrmSessionStatus, UserAccount } from '../types/api';

interface CrmConnectModalProps {
  open: boolean;
  onClose: () => void;
  currentUser: UserAccount;
  crmStatus: CrmSessionStatus | null;
  onStatusChange: (st: CrmSessionStatus) => void;
  onToast: (msg: string) => void;
  onLogActivity: (text: string, icon?: string) => void;
}

export const CrmConnectModal: React.FC<CrmConnectModalProps> = ({
  open,
  onClose,
  currentUser,
  crmStatus,
  onStatusChange,
  onToast,
  onLogActivity,
}) => {
  const [crmUser, setCrmUser] = useState(
    () => crmStatus?.crm_account || currentUser.crm_account || currentUser.email || '',
  );
  const [crmPass, setCrmPass] = useState('');
  const [showPass, setShowPass] = useState(false);
  const [otpCode, setOtpCode] = useState('');
  const [busy, setBusy] = useState(false);
  const [localErr, setLocalErr] = useState('');

  useEffect(() => {
    if (open) {
      setCrmUser(crmStatus?.crm_account || currentUser.crm_account || currentUser.email || '');
      setCrmPass('');
      setOtpCode('');
      setLocalErr('');
      fetchCrmStatusApi()
        .then(onStatusChange)
        .catch(() => { });
    }
  }, [open, currentUser.id]);

  // Poll trạng thái đăng nhập ngầm khi server đang xác thực với MISA ID
  useEffect(() => {
    if (!open || !crmStatus?.login_in_progress) return;
    const t = window.setInterval(async () => {
      try {
        const st = await fetchCrmStatusApi();
        onStatusChange(st);
        if (st.connected && !st.login_in_progress) {
          onLogActivity(`Kết nối phiên AMIS CRM cá nhân (${st.crm_account})`, '🔗');
          onToast('Đã kết nối phiên AMIS CRM thành công!');
        }
      } catch { }
    }, 1800);
    return () => window.clearInterval(t);
  }, [open, crmStatus?.login_in_progress]);

  if (!open) return null;

  const isNeedOtp = crmStatus?.login_in_progress && crmStatus?.step === 'need_otp';
  const isLoggingIn = crmStatus?.login_in_progress && crmStatus?.step !== 'need_otp';

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!crmUser.trim() || !crmPass) return;
    setLocalErr('');
    setBusy(true);
    try {
      const st = await connectCrmApi(crmUser.trim(), crmPass);
      setCrmPass(''); // Xóa ngay mật khẩu khỏi bộ nhớ trình duyệt
      onStatusChange(st);
    } catch (err: any) {
      setLocalErr(err?.message || 'Không thể khởi tạo kết nối AMIS CRM.');
    } finally {
      setBusy(false);
    }
  };

  const handleSubmitOtp = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!otpCode.trim()) return;
    setLocalErr('');
    setBusy(true);
    try {
      const st = await submitCrmOtpApi(otpCode.trim());
      setOtpCode('');
      onStatusChange(st);
    } catch (err: any) {
      setLocalErr(err?.message || 'Không thể gửi mã OTP.');
    } finally {
      setBusy(false);
    }
  };

  const handleManualConnect = async () => {
    setLocalErr('');
    setBusy(true);
    try {
      const st = await connectCrmManualApi(crmUser.trim());
      onStatusChange(st);
      onToast('Đã mở cửa sổ MISA AMIS trực tiếp — bạn tự xác minh CAPTCHA và nhập OTP trên cửa sổ đó.');
    } catch (err: any) {
      setLocalErr(err?.message || 'Không thể mở cửa sổ đăng nhập thủ công.');
    } finally {
      setBusy(false);
    }
  };

  const handleDisconnect = async () => {
    setBusy(true);
    setLocalErr('');
    try {
      const st = await disconnectCrmApi();
      onStatusChange(st);
      onLogActivity('Ngắt kết nối phiên AMIS CRM cá nhân', '🔌');
      onToast('Đã ngắt kết nối AMIS CRM cá nhân');
    } catch (err: any) {
      setLocalErr(err?.message || 'Không thể ngắt kết nối.');
    } finally {
      setBusy(false);
    }
  };

  return (
    <div
      className="fixed inset-0 z-50 grid place-items-center overflow-y-auto bg-black/50 p-4"
      onClick={onClose}
    >
      <div
        className="w-[94vw] max-w-md rounded-2xl bg-white p-6 text-ink shadow-xl"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="mb-3 flex items-center justify-between gap-2">
          <div>
            <h2 className="text-lg font-bold">🔗 Kết nối AMIS CRM cá nhân</h2>
            <p className="text-xs text-slate-500">
              {currentUser.full_name} (@{currentUser.username} • Phòng {currentUser.department})
            </p>
          </div>
          <button type="button" className="ghost !py-1 text-xs" onClick={onClose}>
            ✕
          </button>
        </div>

        {/* Trạng thái hiện tại */}
        <div
          className="mb-3 rounded-xl border p-3 text-xs"
          style={{
            background: crmStatus?.connected
              ? '#f0fdf4'
              : crmStatus?.step === 'error'
                ? '#fef2f2'
                : '#f8fafc',
            borderColor: crmStatus?.connected
              ? '#bbf7d0'
              : crmStatus?.step === 'error'
                ? '#fecaca'
                : '#e2e8f0',
          }}
        >
          <div className="font-bold text-ink">
            {crmStatus?.connected
              ? `✅ Đã kết nối AMIS CRM (${crmStatus.crm_account})`
              : isNeedOtp
                ? '🔐 MISA ID yêu cầu mã xác thực 2 lớp (OTP)'
                : isLoggingIn
                  ? '⏳ Đang xác thực ngầm với MISA AMIS CRM...'
                  : '⚠️ Chưa kết nối AMIS CRM'}
          </div>
          {crmStatus?.message && <p className="mt-1 text-slate-600">{crmStatus.message}</p>}
        </div>

        {crmStatus?.connected && !crmStatus.login_in_progress ? (
          <div className="grid gap-3">
            <p className="text-sm text-slate-600">
              Phiên AMIS CRM riêng của bạn đã được lưu an toàn trên máy chủ. Khi bạn tạo báo giá
              hoặc tra dữ liệu trên LASA - AI CENTER, hệ thống sẽ chạy ngầm hoàn toàn theo đúng quyền
              CRM của tài khoản <b>{crmStatus.crm_account}</b>.
              {crmStatus.auto_relogin
                ? ' MISA hết phiên thì app tự đăng nhập lại, giữ kết nối cho đến khi bạn bấm Ngắt kết nối.'
                : ' Kết nối lại một lần bằng mật khẩu để app tự giữ phiên lâu dài.'}
            </p>
            <div className="flex justify-end gap-2">
              <button
                type="button"
                className="ghost text-red-500"
                disabled={busy}
                onClick={handleDisconnect}
              >
                Ngắt kết nối CRM
              </button>
              <button type="button" className="btn" onClick={onClose}>
                Hoàn tất
              </button>
            </div>
          </div>
        ) : isNeedOtp ? (
          <form className="grid gap-3" onSubmit={handleSubmitOtp}>
            <label className="grid gap-1 text-sm font-medium">
              Mã xác thực OTP (6 số từ Email / SMS / MISA Authenticator)
              <input
                type="text"
                required
                autoFocus
                maxLength={8}
                placeholder="Nhập mã OTP..."
                className="field"
                value={otpCode}
                onChange={(e) => setOtpCode(e.target.value)}
              />
            </label>
            {localErr && <div className="login-error">⚠️ {localErr}</div>}
            <div className="flex justify-end gap-2">
              <button type="button" className="ghost" onClick={onClose}>
                Đóng
              </button>
              <button type="submit" className="btn" disabled={busy}>
                {busy ? 'Đang xác nhận...' : 'Xác nhận OTP'}
              </button>
            </div>
          </form>
        ) : (
          <form className="grid gap-3" onSubmit={handleLogin}>
            <label className="grid gap-1 text-sm font-medium">
              Email / Số điện thoại đăng nhập MISA AMIS
              <input
                type="text"
                required
                autoFocus
                placeholder="vd: maianh@lasa.vn"
                className="field"
                value={crmUser}
                onChange={(e) => setCrmUser(e.target.value)}
                disabled={isLoggingIn}
              />
            </label>

            <label className="grid gap-1 text-sm font-medium">
              Mật khẩu MISA AMIS
              <div className="login-pass-wrap">
                <input
                  type={showPass ? 'text' : 'password'}
                  required
                  placeholder="Nhập mật khẩu AMIS CRM..."
                  className="field w-full"
                  value={crmPass}
                  onChange={(e) => setCrmPass(e.target.value)}
                  disabled={isLoggingIn}
                />
                <button
                  type="button"
                  className="pass-eye-btn"
                  onClick={() => setShowPass((v) => !v)}
                  tabIndex={-1}
                >
                  {showPass ? 'Ẩn' : 'Hiện'}
                </button>
              </div>
            </label>

            <p className="text-[11px] text-slate-500">
              🔒 Đăng nhập chạy ngầm 100% trên máy chủ (không mở cửa sổ, dùng được trên cả điện
              thoại). Mật khẩu được <b>mã hóa</b> lưu trên máy chủ để app tự đăng nhập lại khi MISA
              hết phiên (khoảng 12 giờ), không cần nhập lại. Bấm Ngắt kết nối sẽ xóa luôn mật khẩu.
            </p>

            {localErr && <div className="login-error">⚠️ {localErr}</div>}

            <div className="mt-1 flex flex-wrap justify-end gap-2">
              <button type="button" className="ghost" onClick={onClose}>
                Hủy
              </button>
              <button
                type="button"
                className="ghost"
                disabled={busy || isLoggingIn}
                onClick={handleManualConnect}
              >
                🌐 Mở cửa sổ đăng nhập thủ công
              </button>
              <button type="submit" className="btn" disabled={busy || isLoggingIn}>
                {isLoggingIn ? 'Đang xác thực ngầm...' : '🔐 Đăng nhập & Lưu phiên CRM'}
              </button>
            </div>
          </form>
        )}
      </div>
    </div>
  );
};
