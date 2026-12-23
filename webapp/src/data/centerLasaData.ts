export type ColType = 'text' | 'money' | 'number' | 'date' | 'status';

export interface TableCol {
  key: string;
  label: string;
  type?: ColType;
  options?: string[];
}

export interface TableDef {
  title: string;
  cols: TableCol[];
  rows: Record<string, any>[];
}

export type TableId =
  | 'customers'
  | 'orders'
  | 'vouchers'
  | 'debts'
  | 'products'
  | 'stockMoves'
  | 'employees'
  | 'leaves'
  | 'campaigns'
  | 'tasks'
  | 'approvals'
  | 'users';

export interface DealItem {
  title: string;
  company: string;
  value: number;
  stage: number;
}

export interface ActivityEntry {
  time: string;
  icon: string;
  text: string;
  actor: string;
}

export interface CompanySettings {
  company: string;
  email: string;
  phone: string;
  address: string;
  notify: boolean;
}

export const COLORS = {
  blue: '#0b5cf5',
  green: '#16a34a',
  orange: '#f08c1a',
  purple: '#7c3aed',
  red: '#ef4444',
} as const;

export type ColorKey = keyof typeof COLORS;

export const vnd = (v: number | string) => Number(v || 0).toLocaleString('en-US') + ' đ';

export const dec = (v: number) =>
  v.toLocaleString('vi-VN', { minimumFractionDigits: 1, maximumFractionDigits: 1 });

export const sum = <T,>(arr: T[], fn: (item: T) => number) =>
  arr.reduce((acc, x) => acc + Number(fn(x) || 0), 0);

export const pct = (a: number, b: number) => (b ? dec((a / b) * 100) + '%' : '0%');

export const statusTone = (v: string) =>
  /Hoàn thành|Đã chốt|Đã duyệt|Đang làm|Đang chạy|Hoạt động|Đã thanh toán|^Thu$|Nhập|Trong hạn/.test(
    v,
  )
    ? 'bg-green-100 text-green-700'
    : /Quá hạn|Đã hủy|Từ chối|Đã mất|Nghỉ việc|Đã khóa|^Chi$/.test(v)
      ? 'bg-red-100 text-red-700'
      : 'bg-amber-100 text-amber-700';

export function exportCsv(filename: string, headers: string[], rows: any[][]) {
  const safe = (v: any) => {
    const s = String(v ?? '');
    return '"' + (/^[=+\-@]/.test(s) ? "'" + s : s).replace(/"/g, '""') + '"';
  };
  const csv = '\uFEFF' + [headers, ...rows].map((r) => r.map(safe).join(',')).join('\n');
  const blob = new Blob([csv], { type: 'text/csv;charset=utf-8' });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = `${filename}.csv`;
  a.click();
  URL.revokeObjectURL(a.href);
}

export const MONTHS = [
  'Thg 8/2024',
  'Thg 9/2024',
  'Thg 10/2024',
  'Thg 11/2024',
  'Thg 12/2024',
  'Thg 1/2025',
];

export const SERIES = {
  actual: [24.1, 25.6, 26.4, 27.1, 28.2, 28.8],
  target: [23, 24, 25, 26, 27, 28],
  cashIn: [12.4, 13.6, 14.2, 15, 16.8, 17.9],
  cashOut: [10.1, 10.8, 11.3, 11.9, 13.1, 11.5],
  leads: [820, 910, 980, 1040, 1180, 1260],
  headcount: [168, 172, 175, 179, 183, 186],
  stock: [20.1, 19.8, 19.5, 19.3, 19.1, 18.4],
};

function makeTable(
  title: string,
  rawCols: [string, string, ColType?, string[]?][],
  rawRows: any[][],
): TableDef {
  const cols: TableCol[] = rawCols.map(([key, label, type, options]) => ({
    key,
    label,
    type,
    options,
  }));
  const rows = rawRows.map((r) => Object.fromEntries(cols.map((c, i) => [c.key, r[i]])));
  return { title, cols, rows };
}

export function createInitialTables(): Record<TableId, TableDef> {
  return {
    customers: makeTable(
      'Khách hàng',
      [
        ['name', 'Khách hàng'],
        ['contact', 'Người liên hệ'],
        ['phone', 'Điện thoại'],
        ['value', 'Giá trị', 'money'],
        ['status', 'Trạng thái', 'status', ['Tiềm năng', 'Đang chăm sóc', 'Đã chốt', 'Đã mất']],
      ],
      [
        ['Công ty Minh Phát', 'Trần Minh', '0900 000 001', 1250000000, 'Đang chăm sóc'],
        ['Công ty Sao Mai', 'Lê Mai', '0900 000 002', 860000000, 'Đã chốt'],
        ['Bảo Tín Logistics', 'Trần Bảo', '0900 000 003', 540000000, 'Tiềm năng'],
        ['Nam Phát Group', 'Đỗ Nam', '0900 000 004', 2100000000, 'Đã chốt'],
      ],
    ),
    orders: makeTable(
      'Đơn hàng',
      [
        ['code', 'Mã đơn'],
        ['customer', 'Khách hàng'],
        ['date', 'Ngày', 'date'],
        ['value', 'Giá trị', 'money'],
        ['status', 'Trạng thái', 'status', ['Chờ duyệt', 'Đang giao', 'Hoàn thành', 'Đã hủy']],
      ],
      [
        ['DH01258', 'Công ty Minh Phát', '2025-01-20', 560000000, 'Hoàn thành'],
        ['DH01257', 'Nam Phát Group', '2025-01-19', 1200000000, 'Đang giao'],
        ['DH01256', 'Công ty Sao Mai', '2025-01-17', 430000000, 'Chờ duyệt'],
      ],
    ),
    vouchers: makeTable(
      'Phiếu thu chi',
      [
        ['code', 'Số phiếu'],
        ['type', 'Loại', 'status', ['Thu', 'Chi']],
        ['note', 'Diễn giải'],
        ['date', 'Ngày', 'date'],
        ['value', 'Số tiền', 'money'],
      ],
      [
        ['PT00078', 'Thu', 'Thu tiền đơn DH01258', '2025-01-20', 300000000],
        ['PC00041', 'Chi', 'Chi phí Marketing tháng 01', '2025-01-20', 350000000],
        ['PT00077', 'Thu', 'Thu công nợ Nam Phát', '2025-01-18', 720000000],
      ],
    ),
    debts: makeTable(
      'Công nợ',
      [
        ['partner', 'Đối tượng'],
        ['type', 'Loại', 'status', ['Phải thu', 'Phải trả']],
        ['due', 'Hạn thanh toán', 'date'],
        ['value', 'Số tiền', 'money'],
        ['status', 'Tình trạng', 'status', ['Trong hạn', 'Quá hạn', 'Đã thanh toán']],
      ],
      [
        ['Công ty Minh Phát', 'Phải thu', '2025-02-05', 1850000000, 'Trong hạn'],
        ['Bảo Tín Logistics', 'Phải thu', '2025-01-10', 640000000, 'Quá hạn'],
        ['NCC Đại Việt', 'Phải trả', '2025-01-28', 920000000, 'Trong hạn'],
      ],
    ),
    products: makeTable(
      'Hàng tồn kho',
      [
        ['sku', 'Mã hàng'],
        ['name', 'Tên hàng'],
        ['qty', 'Tồn', 'number'],
        ['min', 'Tồn tối thiểu', 'number'],
        ['price', 'Đơn giá vốn', 'money'],
      ],
      [
        ['SP001', 'Máy in nhiệt', 120, 40, 2500000],
        ['SP002', 'Máy quét mã vạch', 25, 30, 1800000],
        ['SP003', 'Giấy in nhiệt (thùng)', 640, 200, 450000],
        ['SP004', 'Máy POS', 12, 20, 9500000],
      ],
    ),
    stockMoves: makeTable(
      'Nhập / Xuất kho',
      [
        ['code', 'Số phiếu'],
        ['type', 'Loại', 'status', ['Nhập', 'Xuất']],
        ['sku', 'Mã hàng'],
        ['qty', 'Số lượng', 'number'],
        ['date', 'Ngày', 'date'],
      ],
      [
        ['NK00045', 'Nhập', 'SP001', 80, '2025-01-20'],
        ['XK00112', 'Xuất', 'SP003', 150, '2025-01-19'],
      ],
    ),
    employees: makeTable(
      'Nhân viên',
      [
        ['name', 'Họ tên'],
        ['dept', 'Phòng ban', 'status', ['Kinh doanh', 'Kế toán', 'Kho', 'Nhân sự', 'Marketing']],
        ['role', 'Chức vụ'],
        ['salary', 'Lương', 'money'],
        ['status', 'Trạng thái', 'status', ['Đang làm', 'Thử việc', 'Nghỉ việc']],
      ],
      [
        ['Nguyễn Thị Mai Anh', 'Kinh doanh', 'Trưởng nhóm', 28000000, 'Đang làm'],
        ['Lê Văn Hùng', 'Kinh doanh', 'Chuyên viên', 22000000, 'Đang làm'],
        ['Trần Thị Mai', 'Kế toán', 'Kế toán trưởng', 32000000, 'Đang làm'],
        ['Phạm Đức Anh', 'Kho', 'Thủ kho', 18000000, 'Đang làm'],
        ['Hoàng Lan', 'Marketing', 'Chuyên viên', 17000000, 'Thử việc'],
      ],
    ),
    leaves: makeTable(
      'Nghỉ phép',
      [
        ['name', 'Nhân viên'],
        ['from', 'Từ ngày', 'date'],
        ['days', 'Số ngày', 'number'],
        ['reason', 'Lý do'],
        ['status', 'Trạng thái', 'status', ['Chờ duyệt', 'Đã duyệt', 'Từ chối']],
      ],
      [
        ['Lê Văn Hùng', '2025-01-23', 2, 'Việc gia đình', 'Chờ duyệt'],
        ['Hoàng Lan', '2025-01-15', 1, 'Khám sức khỏe', 'Đã duyệt'],
      ],
    ),
    campaigns: makeTable(
      'Chiến dịch',
      [
        ['name', 'Chiến dịch'],
        ['channel', 'Kênh', 'status', ['Facebook', 'Google', 'Zalo', 'Email', 'Sự kiện']],
        ['budget', 'Ngân sách', 'money'],
        ['leads', 'Khách tiềm năng', 'number'],
        ['status', 'Trạng thái', 'status', ['Đang chạy', 'Tạm dừng', 'Kết thúc']],
      ],
      [
        ['Tết 2025', 'Facebook', 350000000, 520, 'Đang chạy'],
        ['Tìm kiếm thương hiệu', 'Google', 220000000, 410, 'Đang chạy'],
        ['Chăm sóc khách cũ', 'Zalo', 60000000, 180, 'Đang chạy'],
        ['Hội thảo quý 4', 'Sự kiện', 180000000, 150, 'Kết thúc'],
      ],
    ),
    tasks: makeTable(
      'Công việc',
      [
        ['title', 'Công việc'],
        ['owner', 'Người phụ trách'],
        ['due', 'Hạn', 'date'],
        ['status', 'Trạng thái', 'status', ['Chưa làm', 'Đang làm', 'Hoàn thành']],
      ],
      [
        ['Duyệt kế hoạch kinh doanh quý 1', 'Nguyễn Văn Hiếu', '2025-01-25', 'Đang làm'],
        ['Họp đối soát công nợ', 'Trần Thị Mai', '2025-01-22', 'Chưa làm'],
      ],
    ),
    approvals: makeTable(
      'Phê duyệt',
      [
        ['title', 'Đề xuất'],
        ['by', 'Người đề xuất'],
        ['value', 'Số tiền', 'money'],
        ['status', 'Trạng thái', 'status', ['Chờ duyệt', 'Đã duyệt', 'Từ chối']],
      ],
      [
        ['Chi phí Marketing tháng 01', 'Vũ Quang Minh', 350000000, 'Đã duyệt'],
        ['Mua thêm máy POS', 'Phạm Đức Anh', 475000000, 'Chờ duyệt'],
        ['Tuyển 3 nhân viên kinh doanh', 'Lê Thu Hà', 66000000, 'Chờ duyệt'],
      ],
    ),
    users: makeTable(
      'Người dùng',
      [
        ['name', 'Họ tên'],
        ['email', 'Email'],
        ['role', 'Quyền', 'status', ['Quản trị', 'Quản lý', 'Nhân viên']],
        ['status', 'Trạng thái', 'status', ['Hoạt động', 'Đã khóa']],
      ],
      [
        ['Nguyễn Văn Hiếu', 'hieu@example.com', 'Quản trị', 'Hoạt động'],
        ['Trần Thị Mai', 'mai@example.com', 'Quản lý', 'Hoạt động'],
      ],
    ),
  };
}

export const SALES_PERF: [string, number, number, number][] = [
  ['Nguyễn Thị Mai Anh', 3980, 3500, 28.4],
  ['Lê Văn Hùng', 3600, 3200, 26.1],
  ['Phạm Đức Anh', 3240, 3000, 23.7],
  ['Nguyễn Thu Hà', 2860, 2800, 21.9],
  ['Vũ Quang Minh', 2560, 2500, 20.3],
];

export const INITIAL_ACTIVITIES: ActivityEntry[] = [
  {
    time: '10:18',
    icon: '✅',
    text: 'Ghi nhận doanh thu đơn hàng DH01258 (560,000,000 đ)',
    actor: 'Trần Thị Mai',
  },
  {
    time: '09:56',
    icon: '🧾',
    text: 'Tạo phiếu thu PT00078 (300,000,000 đ)',
    actor: 'Lê Văn Hùng',
  },
  {
    time: '09:30',
    icon: '📦',
    text: 'Nhập kho lô hàng NK00045 (1,200,000,000 đ)',
    actor: 'Phạm Đức Anh',
  },
  {
    time: '09:12',
    icon: '🤝',
    text: 'Cập nhật công nợ khách hàng Công ty Minh Phát',
    actor: 'Nguyễn Thu Hà',
  },
  {
    time: '08:47',
    icon: '👥',
    text: 'Duyệt chi phí Marketing tháng 01/2025 (350,000,000 đ)',
    actor: 'Vũ Quang Minh',
  },
];

export const STAGES = ['Liên hệ', 'Báo giá', 'Đàm phán', 'Thành công'];

export const INITIAL_DEALS: DealItem[] = [
  { title: 'Triển khai phần mềm kho', company: 'Bảo Tín Logistics', value: 540000000, stage: 2 },
  { title: 'Gói thiết bị bán lẻ', company: 'Công ty Minh Phát', value: 1250000000, stage: 1 },
  { title: 'Nâng cấp hệ thống', company: 'Nam Phát Group', value: 2100000000, stage: 3 },
  { title: 'Website bán hàng', company: 'Công ty Sao Mai', value: 240000000, stage: 0 },
];

export const REPORT_LIST: [string, TableId][] = [
  ['Báo cáo doanh thu', 'orders'],
  ['Báo cáo thu chi', 'vouchers'],
  ['Báo cáo công nợ', 'debts'],
  ['Báo cáo tồn kho', 'products'],
  ['Báo cáo nhân sự', 'employees'],
  ['Báo cáo marketing', 'campaigns'],
];

export const DEFAULT_COMPANY_SETTINGS: CompanySettings = {
  company: 'LASA - AI CENTER',
  email: 'contact@example.com',
  phone: '028 0000 0000',
  address: 'TP. Hồ Chí Minh',
  notify: true,
};
