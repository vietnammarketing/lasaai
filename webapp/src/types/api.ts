export interface QuotationTableRow {
  product: string;
  carrier: string;
  days: string;
  data: string;
  quantity: number;
  price: string;
}

export interface ChatResponse {
  steps: string[];
  result?: string | null;
  bg_code?: string | null;
  customer?: string | null;
  zalo_contact?: string | null;
  zalo_sent: boolean;
  zalo_pending?: boolean;
  zalo_message?: string | null;
  table_rows: QuotationTableRow[];
  summary?: string | null;
  products_count: number;
  file?: string | null;
  download_url?: string | null;
  screenshot?: string | null;
  error?: string | null;
}

export interface ZaloSendResponse {
  sent: boolean;
  message_sent: boolean;
  file_sent: boolean;
  suggestions: string[];
  error?: string | null;
}

export interface ModuleInfo {
  id: string;
  name: string;
  icon: string;
  badge: string;
  active: boolean;
  description: string;
}

export interface SystemStatusResponse {
  brand: string;
  ai_provider: string;
  admin_url: string;
  headless: boolean;
  modules: ModuleInfo[];
}

export interface AttachedFile {
  name: string;
  size: number;
  textContent: string;
  rawFile?: File;
}

export type ChatMessage =
  | {
      id: string;
      role: 'user';
      text: string;
      files: string[];
    }
  | {
      id: string;
      role: 'bot';
      data?: ChatResponse;
      bhld?: BhldJob;
      errorText?: string;
    };

export interface ChatSession {
  id: string;
  title: string;
  createdAt: number;
  messages: ChatMessage[];
  module?: string;
  skillId?: string;
  bhldJobId?: string;
}

export interface BusinessSkillInfo {
  id: string;
  title: string;
  category: string;
  icon: string;
  description: string;
  references: string[];
  assets: string[];
}

// ── Module Báo giá BHLĐ ──
export interface BhldHandover {
  crm_status: string;
  customer: string;
  customer_group: string;
  price_type: string;
  output: string;
  quoter: string;
}

export interface BhldLine {
  price_basis?: 'confirmed' | 'estimate' | 'unknown';
  vat_percent?: number | null;
  code: string;
  name: string;
  unit: string;
  quantity: number | null;
  unit_price: number | null;
  amount: number | null;
  availability: string;
  note: string;
}

export interface BhldResult {
  retail?: {
    confirmed: number;
    projected: number | null;
    estimates: boolean;
    missing: string[];
    shipping: number | null;
    zalo: string;
  };
  status: 'need_info' | 'done' | 'cancelled' | 'error';
  message: string;
  questions: string[];
  customer: string | null;
  quote_number: string | null;
  lines: BhldLine[];
  totals: { before_vat: number | null; vat: number | null; total: number | null };
  warnings: string[];
  pending: string[];
  files: string[];
  suggested_reply?: string | null;
}

export type BhldStatus = 'queued' | 'running' | 'need_info' | 'done' | 'cancelled' | 'error';

export interface BhldJob {
  id: string;
  status: BhldStatus;
  result: BhldResult | null;
  error: string | null;
  progress: string[];
  skill_id?: string;
  created_at: number;
  updated_at: number;
  started_at?: number;
  active_completed_seconds?: number;
  waiting_completed_seconds?: number;
  active_seconds?: number;
  waiting_seconds?: number;
  total_seconds?: number;
  wait_started_at?: number | null;
  finished_at?: number | null;
}


export interface BhldHistorySession {
  job_id: string;
  skill_id: string;
  created_at: number;
  updated_at: number;
  items: { text: string | null; files: string[]; job: BhldJob }[];
}

export interface BhldHistory {
  sessions: BhldHistorySession[];
  hidden: string[];
  cursor: number;
}

export interface CrmSessionStatus {
  user_id: number;
  full_name: string;
  department: string;
  crm_account: string;
  connected: boolean;
  login_in_progress: boolean;
  auto_relogin?: boolean;
  step: 'idle' | 'logging_in' | 'need_otp' | 'connected' | 'error' | string;
  last_login_at: string;
  profile_dir: string;
  message: string;
}

// ── Quản trị Tài khoản & Phân quyền Module ──
export type UserRole = 'admin' | 'manager' | 'staff';

export interface UserAccount {
  id: number;
  username: string;
  email: string;
  full_name: string;
  title: string;
  department: string;
  salary: number;
  employment_status: string;
  crm_account?: string;
  phone?: string;
  role: UserRole;
  allowed_modules: string[];
  is_active: boolean;
  created_at: string;
}

export interface LoginResponse {
  token: string;
  user: UserAccount;
}

export interface UserCreatePayload {
  username: string;
  email: string;
  full_name: string;
  title: string;
  department: string;
  salary: number;
  employment_status: string;
  crm_account?: string;
  phone?: string;
  role: UserRole;
  password: string;
  allowed_modules: string[];
  is_active: boolean;
}

export interface UserUpdatePayload {
  email: string;
  full_name: string;
  title: string;
  department: string;
  salary: number;
  employment_status: string;
  crm_account?: string;
  phone?: string;
  role: UserRole;
  allowed_modules: string[];
  is_active: boolean;
  new_password?: string | null;
}


export interface PasswordResetInfo {
  id: number;
  username: string;
  full_name: string;
  email: string;
  code: string;
  created_at: string;
  expires_in_minutes: number;
}

// ── Đơn nghỉ phép (Nhân viên tạo theo tài khoản đăng nhập, Ban giám đốc duyệt) ──
export interface LeaveRequest {
  id: number;
  user_id: number;
  username: string;
  full_name: string;
  department: string;
  title: string;
  leave_type: string;
  start_date: string;
  start_time: string;
  end_date: string;
  end_time: string;
  days: number;
  duration_label: string;
  reason: string;
  status: 'Chờ duyệt' | 'Đã duyệt' | 'Từ chối' | string;
  approver_name: string;
  decision_note: string;
  decided_at: string;
  created_at: string;
}

export interface LeaveCreatePayload {
  leave_type: string;
  start_date: string;
  start_time: string;
  end_date: string;
  end_time: string;
  reason: string;
}
