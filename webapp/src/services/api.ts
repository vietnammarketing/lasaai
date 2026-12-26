import type {
  BhldHandover,
  BhldHistory,
  BhldJob,
  BusinessSkillInfo,
  ChatResponse,
  CrmSessionStatus,
  LeaveCreatePayload,
  LeaveRequest,
  LoginResponse,
  PasswordResetInfo,
  SystemStatusResponse,
  UserAccount,
  UserCreatePayload,
  UserUpdatePayload,
  ZaloSendResponse,
} from '../types/api';

const API_OVERRIDE_KEY = 'lasaai_server_url';
const API_TOKEN_KEY = 'lasaai_api_token';
const DEFAULT_MOBILE_SERVER = (
  import.meta.env.VITE_MOBILE_API_URL || 'http://192.168.100.173:9090'
).replace(/\/$/, '');

function readStorage(key: string): string {
  try {
    return localStorage.getItem(key) || '';
  } catch {
    return '';
  }
}

function writeStorage(key: string, value: string): void {
  try {
    if (value) localStorage.setItem(key, value);
    else localStorage.removeItem(key);
  } catch {}
}

export class AuthError extends Error {
  constructor(msg?: string) {
    super(msg || 'Phiên đăng nhập đã hết hạn. Vui lòng đăng nhập lại.');
    this.name = 'AuthError';
  }
}

export function isCapacitorNative(): boolean {
  const { protocol, hostname, port } = window.location;
  if (protocol === 'capacitor:' || protocol === 'ionic:') return true;
  if (hostname === 'localhost' && port === '') return true;
  return false;
}

export function getApiBase(): string {
  const saved = readStorage(API_OVERRIDE_KEY);
  if (saved) return saved.replace(/\/$/, '');
  const envUrl = (import.meta.env.VITE_API_BASE_URL || '').replace(/\/$/, '');
  if (envUrl) return envUrl;
  if (isCapacitorNative()) return DEFAULT_MOBILE_SERVER;
  return '';
}

export function setApiBaseOverride(url: string): void {
  writeStorage(API_OVERRIDE_KEY, url.trim().replace(/\/$/, ''));
}

export function getApiToken(): string {
  return readStorage(API_TOKEN_KEY);
}

export function setApiToken(token: string): void {
  writeStorage(API_TOKEN_KEY, token.trim());
}

function authHeaders(extra: Record<string, string> = {}): Record<string, string> {
  const token = getApiToken();
  return token ? { ...extra, Authorization: `Bearer ${token}` } : extra;
}

async function request<T>(
  path: string,
  init: RequestInit = {},
  skipAuthEvent = false,
): Promise<T> {
  const resp = await fetch(resolveBackendUrl(path), {
    ...init,
    headers: authHeaders((init.headers as Record<string, string>) || {}),
  });
  if (resp.status === 401) {
    let detail = '';
    try {
      detail = (await resp.json())?.detail || '';
    } catch {}
    if (!skipAuthEvent) {
      window.dispatchEvent(new CustomEvent('lasaai:unauthorized'));
    }
    throw new AuthError(detail || undefined);
  }
  if (!resp.ok) {
    let detail = '';
    try {
      detail = (await resp.json())?.detail || '';
    } catch {}
    throw new Error(typeof detail === 'string' && detail ? detail : `HTTP ${resp.status}`);
  }
  return resp.json();
}

export function resolveFileUrl(path?: string | null): string {
  const url = resolveBackendUrl(path);
  const token = getApiToken();
  if (!url || !token) return url;
  return `${url}${url.includes('?') ? '&' : '?'}token=${encodeURIComponent(token)}`;
}

export function resolveBackendUrl(path?: string | null): string {
  if (!path) return '';
  if (path.startsWith('http://') || path.startsWith('https://')) return path;
  const base = getApiBase();
  return `${base}${path.startsWith('/') ? '' : '/'}${path}`;
}

const jsonPost = (body: unknown, method = 'POST'): RequestInit => ({
  method,
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify(body),
});

// ── Auth & Quản trị tài khoản ──
export async function loginApi(username: string, password: string): Promise<LoginResponse> {
  const res = await request<LoginResponse>(
    '/api/auth/login',
    jsonPost({ username, password }),
    true,
  );
  setApiToken(res.token);
  return res;
}

export async function logoutApi(): Promise<void> {
  try {
    await request('/api/auth/logout', { method: 'POST' }, true);
  } catch {
    // Bỏ qua lỗi mạng khi đăng xuất
  } finally {
    setApiToken('');
  }
}

export function fetchMeApi(): Promise<UserAccount> {
  return request<UserAccount>('/api/auth/me', {}, true);
}

export function changePasswordApi(
  currentPassword: string,
  newPassword: string,
): Promise<{ ok: boolean; message: string }> {
  return request('/api/auth/change-password', jsonPost({
    current_password: currentPassword,
    new_password: newPassword,
  }), true);
}

export function fetchUsersApi(): Promise<UserAccount[]> {
  return request<UserAccount[]>('/api/users');
}

export function createUserApi(payload: UserCreatePayload): Promise<UserAccount> {
  return request<UserAccount>('/api/users', jsonPost(payload));
}

export function updateUserApi(userId: number, payload: UserUpdatePayload): Promise<UserAccount> {
  return request<UserAccount>(`/api/users/${userId}`, jsonPost(payload, 'PUT'));
}

export function deleteUserApi(userId: number): Promise<{ ok: boolean }> {
  return request<{ ok: boolean }>(`/api/users/${userId}`, { method: 'DELETE' });
}

export function forgotPasswordApi(
  identifier: string,
): Promise<{ ok: boolean; message: string; delivery: string }> {
  return request('/api/auth/forgot-password', jsonPost({ identifier }), true);
}

export function resetPasswordApi(
  identifier: string,
  code: string,
  newPassword: string,
): Promise<{ ok: boolean; message: string }> {
  return request(
    '/api/auth/reset-password',
    jsonPost({ identifier, code, new_password: newPassword }),
    true,
  );
}

export function fetchResetRequestsApi(): Promise<PasswordResetInfo[]> {
  return request<PasswordResetInfo[]>('/api/users/reset-requests');
}

// ── Đơn nghỉ phép (Nhân viên tạo, Ban giám đốc duyệt) ──
export function fetchLeavesApi(): Promise<LeaveRequest[]> {
  return request<LeaveRequest[]>('/api/leaves');
}

export function createLeaveApi(payload: LeaveCreatePayload): Promise<LeaveRequest> {
  return request<LeaveRequest>('/api/leaves', jsonPost(payload));
}

export function decideLeaveApi(
  leaveId: number,
  status: 'Đã duyệt' | 'Từ chối',
  decisionNote = '',
): Promise<LeaveRequest> {
  return request<LeaveRequest>(
    `/api/leaves/${leaveId}/decision`,
    jsonPost({ status, decision_note: decisionNote }),
  );
}

export function deleteLeaveApi(leaveId: number): Promise<{ ok: boolean }> {
  return request<{ ok: boolean }>(`/api/leaves/${leaveId}`, { method: 'DELETE' });
}

// ── Hệ thống & Báo giá eSIM ──
export function fetchSystemStatus(): Promise<SystemStatusResponse> {
  return request<SystemStatusResponse>('/api/system');
}

export function sendChatRequest(
  message: string,
  moduleId: string,
  signal?: AbortSignal,
): Promise<ChatResponse> {
  return request<ChatResponse>('/api/chat', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ message, module: moduleId }),
    signal,
  });
}

export function sendZaloQuote(payload: {
  bg_code: string;
  contact: string;
  message: string;
  skip_message?: boolean;
}): Promise<ZaloSendResponse> {
  return request<ZaloSendResponse>('/api/zalo/send', jsonPost(payload));
}

// ── Module Báo giá BHLĐ ──
export async function uploadBhldFile(
  file: File,
): Promise<{ name: string; path: string; size: number }> {
  return request<{ name: string; path: string; size: number }>(
    `/api/bhld/upload?filename=${encodeURIComponent(file.name)}`,
    {
      method: 'POST',
      headers: { 'Content-Type': 'application/octet-stream' },
      body: file,
    },
  );
}

export function fetchBusinessSkillsApi(): Promise<BusinessSkillInfo[]> {
  return request<BusinessSkillInfo[]>('/api/bhld/skills');
}

export function createBhldJob(
  text: string,
  handover: BhldHandover,
  attachments: string[] = [],
  skillId = 'lasa-bao-gia-khach-truc-tiep',
): Promise<BhldJob> {
  return request<BhldJob>(
    '/api/bhld/jobs',
    jsonPost({ request: text, handover, attachments, skill_id: skillId }),
  );
}

export function replyBhldJob(
  jobId: string,
  message: string,
  attachments: string[] = [],
): Promise<BhldJob> {
  return request<BhldJob>(
    `/api/bhld/jobs/${jobId}/reply`,
    jsonPost({ message, attachments }),
  );
}

export function getBhldJob(jobId: string): Promise<BhldJob> {
  return request<BhldJob>(`/api/bhld/jobs/${jobId}`);
}

/** Lịch sử chat theo tài khoản, lưu trên máy chủ nên máy nào cũng thấy. */
export function fetchBhldHistory(since = 0): Promise<BhldHistory> {
  return request<BhldHistory>(`/api/bhld/history?since=${since}`);
}

export function hideBhldJob(jobId: string): Promise<{ ok: boolean }> {
  return request<{ ok: boolean }>(`/api/bhld/jobs/${jobId}/hide`, { method: 'POST' });
}

export function cancelBhldJob(jobId: string): Promise<BhldJob> {
  return request<BhldJob>(`/api/bhld/jobs/${jobId}/cancel`, { method: 'POST' });
}

export function bhldFileUrl(path: string): string {
  return resolveFileUrl(`/api/bhld/file?path=${encodeURIComponent(path)}`);
}

// ── Phiên AMIS CRM chạy ngầm (Headless) riêng theo từng nhân sự ──
export function fetchCrmStatusApi(): Promise<CrmSessionStatus> {
  return request<CrmSessionStatus>('/api/bhld/crm/status');
}

export function connectCrmApi(
  crmUsername: string,
  crmPassword: string,
): Promise<CrmSessionStatus> {
  return request<CrmSessionStatus>(
    '/api/bhld/crm/connect',
    jsonPost({ crm_username: crmUsername, crm_password: crmPassword }),
  );
}

export function connectCrmManualApi(crmUsername = ''): Promise<CrmSessionStatus> {
  const qs = crmUsername ? `?crm_username=${encodeURIComponent(crmUsername)}` : '';
  return request<CrmSessionStatus>(`/api/bhld/crm/connect-manual${qs}`, { method: 'POST' });
}

export function submitCrmOtpApi(otpCode: string): Promise<CrmSessionStatus> {
  return request<CrmSessionStatus>('/api/bhld/crm/otp', jsonPost({ otp_code: otpCode }));
}

export function disconnectCrmApi(): Promise<CrmSessionStatus> {
  return request<CrmSessionStatus>('/api/bhld/crm/disconnect', { method: 'POST' });
}
