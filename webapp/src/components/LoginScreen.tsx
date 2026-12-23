import React, { useState } from 'react';
import {
  forgotPasswordApi,
  getApiBase,
  loginApi,
  resetPasswordApi,
  setApiBaseOverride,
} from '../services/api';
import type { UserAccount } from '../types/api';

interface LoginScreenProps {
  onLoginSuccess: (user: UserAccount) => void;
}

type ViewMode = 'login' | 'forgot_step1' | 'forgot_step2';

export const LoginScreen: React.FC<LoginScreenProps> = ({ onLoginSuccess }) => {
  const [mode, setMode] = useState<ViewMode>('login');

  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [showPass, setShowPass] = useState(false);

  // Forgot password states
  const [resetIdentifier, setResetIdentifier] = useState('');
  const [resetCode, setResetCode] = useState('');
  const [newPass, setNewPass] = useState('');
  const [confirmNewPass, setConfirmNewPass] = useState('');

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');

  const [showServerCfg, setShowServerCfg] = useState(false);
  const [serverUrl, setServerUrl] = useState(() => getApiBase());

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!username.trim() || !password) return;
    setError('');
    setNotice('');
    setLoading(true);
    try {
      if (showServerCfg) {
        setApiBaseOverride(serverUrl);
      }
      const res = await loginApi(username.trim(), password);
      onLoginSuccess(res.user);
    } catch (err: any) {
      setError(err?.message || 'Đăng nhập thất bại. Vui lòng kiểm tra lại kết nối.');
    } finally {
      setLoading(false);
    }
  };

  const handleRequestReset = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!resetIdentifier.trim()) return;
    setError('');
    setNotice('');
    setLoading(true);
    try {
      const res = await forgotPasswordApi(resetIdentifier.trim());
      setNotice(res.message);
      setResetCode('');
      setNewPass('');
      setConfirmNewPass('');
      setMode('forgot_step2');
    } catch (err: any) {
      setError(err?.message || 'Không thể gửi yêu cầu quên mật khẩu.');
    } finally {
      setLoading(false);
    }
  };

  const handleConfirmReset = async (e: React.FormEvent) => {
    e.preventDefault();
    if (newPass.length < 6) {
      setError('Mật khẩu mới phải có ít nhất 6 ký tự.');
      return;
    }
    if (newPass !== confirmNewPass) {
      setError('Mật khẩu xác nhận không khớp.');
      return;
    }
    setError('');
    setLoading(true);
    try {
      const res = await resetPasswordApi(resetIdentifier.trim(), resetCode.trim(), newPass);
      setUsername(resetIdentifier.trim());
      setPassword('');
      setNotice(res.message);
      setMode('login');
    } catch (err: any) {
      setError(err?.message || 'Không thể đặt lại mật khẩu.');
    } finally {
      setLoading(false);
    }
  };

  const quickFill = (u: string, p: string) => {
    setUsername(u);
    setPassword(p);
    setError('');
    setNotice('');
  };

  return (
    <div className="login-page">
      <div className="login-card">
        <div className="login-brand">
          <div className="login-logo-box">
            <svg viewBox="0 0 24 24" className="h-10 w-10">
              <path fill="#38bdf8" d="M12 1l10 5.5-10 5.5L2 6.5z" />
              <path fill="#0b5cf5" d="M2 8l9 5v10l-9-5z" />
              <path fill="#7dd3fc" d="M22 8l-9 5v10l9-5z" />
            </svg>
          </div>
          <div>
            <h1 className="login-title">LASA - AI CENTER</h1>
            <p className="login-subtitle">
              {mode === 'login'
                ? 'Hệ thống Quản trị & Trợ lý Nghiệp vụ AI'
                : 'Khôi phục mật khẩu tài khoản'}
            </p>
          </div>
        </div>

        {notice && (
          <div
            style={{
              background: '#f0fdf4',
              border: '1px solid #bbf7d0',
              color: '#15803d',
              borderRadius: '10px',
              padding: '9px 12px',
              fontSize: '13px',
              fontWeight: 500,
            }}
          >
            ✅ {notice}
          </div>
        )}

        {mode === 'login' && (
          <>
            <form onSubmit={handleLogin} className="grid gap-3">
              <label className="grid gap-1 text-sm font-semibold">
                Tên đăng nhập hoặc Email
                <input
                  type="text"
                  required
                  autoFocus
                  autoComplete="username"
                  placeholder="Ví dụ: admin hoặc sale@lasa.vn"
                  className="field login-input"
                  value={username}
                  onChange={(e) => setUsername(e.target.value)}
                />
              </label>

              <label className="grid gap-1 text-sm font-semibold">
                <div className="flex items-center justify-between">
                  <span>Mật khẩu</span>
                  <button
                    type="button"
                    className="text-xs font-semibold text-brand"
                    onClick={() => {
                      setResetIdentifier(username);
                      setError('');
                      setNotice('');
                      setMode('forgot_step1');
                    }}
                  >
                    Quên mật khẩu?
                  </button>
                </div>
                <div className="login-pass-wrap">
                  <input
                    type={showPass ? 'text' : 'password'}
                    required
                    autoComplete="current-password"
                    placeholder="Nhập mật khẩu..."
                    className="field login-input w-full"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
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

              {error && <div className="login-error">⚠️ {error}</div>}

              <button type="submit" className="btn login-submit-btn" disabled={loading}>
                {loading ? 'Đang xác thực...' : 'Đăng nhập hệ thống →'}
              </button>
            </form>

            <div className="login-demo-box">
              <p className="text-xs font-semibold text-slate-500">
                Điền nhanh tài khoản mẫu phân quyền:
              </p>
              <div className="mt-1 flex flex-wrap gap-2">
                <button
                  type="button"
                  className="demo-chip"
                  onClick={() => quickFill('admin', 'admin123')}
                >
                  👔 Quản trị (Đủ 9 module)
                </button>
                <button
                  type="button"
                  className="demo-chip"
                  onClick={() => quickFill('sale', 'sale123')}
                >
                  📊 Kinh doanh (KD &amp; Báo giá AI)
                </button>
                <button
                  type="button"
                  className="demo-chip"
                  onClick={() => quickFill('ketoan', 'ketoan123')}
                >
                  🪙 Kế toán (KT &amp; Báo cáo)
                </button>
              </div>
            </div>
          </>
        )}

        {mode === 'forgot_step1' && (
          <form onSubmit={handleRequestReset} className="grid gap-3">
            <p className="text-sm text-slate-600">
              Nhập tên đăng nhập hoặc email tài khoản của bạn để hệ thống tạo mã xác nhận 6 số
              (OTP) đặt lại mật khẩu.
            </p>
            <label className="grid gap-1 text-sm font-semibold">
              Tên đăng nhập hoặc Email
              <input
                type="text"
                required
                autoFocus
                placeholder="Ví dụ: sale hoặc sale@lasa.vn"
                className="field login-input"
                value={resetIdentifier}
                onChange={(e) => setResetIdentifier(e.target.value)}
              />
            </label>

            {error && <div className="login-error">⚠️ {error}</div>}

            <button type="submit" className="btn login-submit-btn" disabled={loading}>
              {loading ? 'Đang tạo mã...' : 'Gửi yêu cầu đặt lại mật khẩu'}
            </button>

            <button
              type="button"
              className="ghost"
              onClick={() => {
                setError('');
                setNotice('');
                setMode('login');
              }}
            >
              ← Quay lại đăng nhập
            </button>
          </form>
        )}

        {mode === 'forgot_step2' && (
          <form onSubmit={handleConfirmReset} className="grid gap-3">
            <label className="grid gap-1 text-sm font-semibold">
              Tài khoản
              <input
                type="text"
                required
                className="field login-input"
                value={resetIdentifier}
                onChange={(e) => setResetIdentifier(e.target.value)}
              />
            </label>

            <label className="grid gap-1 text-sm font-semibold">
              Mã xác nhận 6 số (OTP)
              <input
                type="text"
                required
                autoFocus
                maxLength={6}
                placeholder="Nhập 6 chữ số (vd: 482910)"
                className="field login-input"
                value={resetCode}
                onChange={(e) => setResetCode(e.target.value)}
              />
            </label>

            <label className="grid gap-1 text-sm font-semibold">
              Mật khẩu mới (tối thiểu 6 ký tự)
              <input
                type="password"
                required
                minLength={6}
                placeholder="Nhập mật khẩu mới..."
                className="field login-input"
                value={newPass}
                onChange={(e) => setNewPass(e.target.value)}
              />
            </label>

            <label className="grid gap-1 text-sm font-semibold">
              Nhập lại mật khẩu mới
              <input
                type="password"
                required
                minLength={6}
                placeholder="Xác nhận mật khẩu mới..."
                className="field login-input"
                value={confirmNewPass}
                onChange={(e) => setConfirmNewPass(e.target.value)}
              />
            </label>

            {error && <div className="login-error">⚠️ {error}</div>}

            <button type="submit" className="btn login-submit-btn" disabled={loading}>
              {loading ? 'Đang cập nhật...' : 'Xác nhận đặt lại mật khẩu'}
            </button>

            <button
              type="button"
              className="ghost"
              onClick={() => {
                setError('');
                setMode('login');
              }}
            >
              ← Quay lại đăng nhập
            </button>
          </form>
        )}

        <div className="login-server-toggle">
          <button
            type="button"
            className="text-xs font-medium text-slate-500"
            onClick={() => setShowServerCfg((v) => !v)}
          >
            ⚙️ {showServerCfg ? 'Ẩn cấu hình máy chủ' : 'Cấu hình địa chỉ máy chủ (Mobile App)'}
          </button>

          {showServerCfg && (
            <div className="mt-2 grid gap-2">
              <input
                type="text"
                className="field text-xs"
                placeholder="Mặc định cùng domain (vd: http://192.168.100.173:9090)"
                value={serverUrl}
                onChange={(e) => setServerUrl(e.target.value)}
              />
              <button
                type="button"
                className="ghost !py-1 text-xs"
                onClick={() => {
                  setApiBaseOverride(serverUrl);
                  setShowServerCfg(false);
                }}
              >
                Lưu địa chỉ máy chủ
              </button>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
