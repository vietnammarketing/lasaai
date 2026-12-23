import React from 'react';
import {
  ActivityEntry,
  COLORS,
  DealItem,
  SERIES,
  TableDef,
  TableId,
  statusTone,
  sum,
  vnd,
} from '../data/centerLasaData';
import type { LeaveRequest, UserAccount } from '../types/api';
import { DEPARTMENTS, DEPARTMENT_META } from './AccountModals';
import {
  ActivityLogCard,
  CardHead,
  KpiGrid,
  ProgressBarsCard,
  SalesPerformanceCard,
  SvgChartCard,
} from './AdminWidgets';
import { canApproveLeaves } from './LeaveManagement';

export function getDepartmentDashboardSubtitle(user: UserAccount): string {
  if (user.role === 'admin' || user.department === 'Ban giám đốc') {
    return 'Tổng quan điều hành toàn công ty, doanh thu, dòng tiền và các yêu cầu chờ Ban giám đốc phê duyệt.';
  }
  switch (user.department) {
    case 'Kinh doanh':
      return 'Tổng quan Phòng Kinh doanh — Báo giá BHLĐ (LASA), khách hàng, đơn hàng và cơ hội bán hàng.';
    case 'Kế toán':
      return 'Tổng quan Phòng Kế toán — dòng tiền thu chi, công nợ phải thu / phải trả và báo cáo tài chính.';
    case 'Kho':
      return 'Tổng quan Phòng Kho — tồn kho, phiếu nhập xuất và cảnh báo mặt hàng dưới định mức.';
    case 'Nhân sự':
      return 'Tổng quan Phòng Nhân sự — cơ cấu nhân viên theo phòng ban, quỹ lương và theo dõi đơn nghỉ phép.';
    case 'Marketing':
      return 'Tổng quan Phòng Marketing — chiến dịch đang chạy, ngân sách và khách hàng tiềm năng.';
    case 'Kỹ thuật / IT':
      return 'Tổng quan Phòng Kỹ thuật / IT — trạng thái AI Engine, kết nối Mobile App và nhật ký hệ thống.';
    default:
      return `Tổng quan không gian làm việc Phòng ${user.department || 'LASA - AI CENTER'}.`;
  }
}

interface QuickAction {
  icon: string;
  label: string;
  sub: string;
  onClick: () => void;
  primary?: boolean;
}

interface DepartmentDashboardProps {
  currentUser: UserAccount;
  allowedModuleKeys: string[];
  tables: Record<TableId, TableDef>;
  deals: DealItem[];
  hrUsers: UserAccount[];
  leaves: LeaveRequest[];
  activities: ActivityEntry[];
  aiProvider: string;
  adminUrl: string;
  chartRange: number;
  onChartRangeChange: (n: number) => void;
  onNavigate: (mod: any, tab?: number) => void;
  onOpenMyLeaves: () => void;
}

const QuickActionBar: React.FC<{
  department: string;
  actions: QuickAction[];
}> = ({ department, actions }) => {
  const meta = DEPARTMENT_META[department];
  return (
    <div className="card">
      <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-2">
          <span className="text-lg">{meta?.icon || '🏢'}</span>
          <div>
            <h2 className="font-bold text-ink">
              Không gian làm việc • Phòng {department || 'LASA - AI CENTER'}
            </h2>
            {meta?.desc && <p className="text-xs text-slate-500">{meta.desc}</p>}
          </div>
        </div>
        {meta?.isApprover && (
          <span className="rounded-full bg-blue-100 px-2.5 py-0.5 text-xs font-semibold text-blue-700">
            👑 Cấp phê duyệt toàn công ty
          </span>
        )}
      </div>
      <div className="grid gap-2.5 sm:grid-cols-2 xl:grid-cols-4">
        {actions.map((a) => (
          <button
            key={a.label}
            type="button"
            onClick={a.onClick}
            className="flex items-center gap-3 rounded-xl border border-slate-200 p-3 text-left transition hover:bg-slate-50"
            style={
              a.primary
                ? { background: '#eff6ff', borderColor: '#93c5fd' }
                : { background: '#ffffff' }
            }
          >
            <span className="grid h-10 w-10 shrink-0 place-items-center rounded-xl bg-white text-xl shadow-sm">
              {a.icon}
            </span>
            <div className="min-w-0">
              <div className="truncate text-sm font-bold text-ink">{a.label}</div>
              <div className="truncate text-xs text-slate-500">{a.sub}</div>
            </div>
          </button>
        ))}
      </div>
    </div>
  );
};

export const DepartmentDashboard: React.FC<DepartmentDashboardProps> = ({
  currentUser,
  allowedModuleKeys,
  tables,
  deals,
  hrUsers,
  leaves,
  activities,
  aiProvider,
  adminUrl,
  chartRange,
  onChartRangeChange,
  onNavigate,
  onOpenMyLeaves,
}) => {
  const countRows = (id: TableId, pred: (r: Record<string, any>) => boolean) =>
    tables[id].rows.filter(pred).length;

  const totalCol = (
    id: TableId,
    key: string,
    pred: (r: Record<string, any>) => boolean = () => true,
  ) => sum(tables[id].rows.filter(pred), (r) => Number(r[key] || 0));

  const myLeaves = leaves.filter((l) => l.user_id === currentUser.id);
  const myPendingLeaves = myLeaves.filter((l) => l.status === 'Chờ duyệt').length;
  const allPendingLeaves = leaves.filter((l) => l.status === 'Chờ duyệt');

  const isExecutive = currentUser.role === 'admin' || currentUser.department === 'Ban giám đốc';
  const dept = isExecutive ? 'Ban giám đốc' : currentUser.department || 'Kinh doanh';

  const openLeaveView = () => {
    if (allowedModuleKeys.includes('hr')) {
      onNavigate('hr', 2);
    } else {
      onOpenMyLeaves();
    }
  };

  /* ================= 1. BAN GIÁM ĐỐC / QUẢN TRỊ TOÀN CÔNG TY ================= */
  if (dept === 'Ban giám đốc') {
    const pendingApprovals = countRows('approvals', (r) => r.status === 'Chờ duyệt');
    const actions: QuickAction[] = [
      {
        icon: '⏳',
        label: `Phê duyệt (${pendingApprovals + allPendingLeaves.length})`,
        sub: `${allPendingLeaves.length} đơn nghỉ • ${pendingApprovals} đề xuất`,
        onClick: () => onNavigate('board', 1),
        primary: pendingApprovals + allPendingLeaves.length > 0,
      },
      {
        icon: '🤖',
        label: 'Báo giá AI (BHLĐ LASA)',
        sub: 'Tra AMIS CRM & xuất Excel chuẩn LASA',
        onClick: () => onNavigate('business', 1),
      },
      {
        icon: '👥',
        label: 'Nhân sự & Phân quyền',
        sub: `${hrUsers.length} nhân sự theo phòng ban`,
        onClick: () => onNavigate('hr', 1),
      },
      {
        icon: '📄',
        label: 'Báo cáo tổng hợp',
        sub: 'Biểu đồ & xuất dữ liệu CSV',
        onClick: () => onNavigate('reports', 0),
      },
    ];

    return (
      <>
        <QuickActionBar department="Ban giám đốc" actions={actions} />

        <KpiGrid
          list={[
            { label: 'Doanh thu tháng', value: vnd(28750000000), icon: '📊', color: 'blue', change: 15.8 },
            { label: 'Dòng tiền thuần', value: vnd(6420000000), icon: '🪙', color: 'green', change: 22.4 },
            { label: 'Công nợ phải thu', value: vnd(12480000000), icon: '🤝', color: 'orange', change: 5.6, badIfUp: true },
            { label: 'Tồn kho', value: vnd(18400000000), icon: '📦', color: 'purple', change: -3.9, badIfUp: true },
            { label: 'Chờ Ban GĐ duyệt', value: pendingApprovals + allPendingLeaves.length, icon: '⏳', color: 'red' },
          ]}
        />

        {allPendingLeaves.length > 0 && canApproveLeaves(currentUser) && (
          <div
            className="card flex flex-wrap items-center justify-between gap-3"
            style={{ background: '#fffbeb', borderColor: '#fde68a' }}
          >
            <div>
              <p className="font-bold text-amber-700">
                📅 Có {allPendingLeaves.length} đơn nghỉ phép đang chờ Ban giám đốc phê duyệt
              </p>
              <p className="text-xs text-slate-600">
                {allPendingLeaves
                  .slice(0, 3)
                  .map((l) => `${l.full_name} (${l.department} • ${l.duration_label || `${l.days} ngày`})`)
                  .join(' • ')}
              </p>
            </div>
            <button type="button" className="btn" onClick={() => onNavigate('board', 1)}>
              Xem &amp; Duyệt ngay →
            </button>
          </div>
        )}

        <div className="grid gap-4 xl:grid-cols-2">
          <SvgChartCard
            icon="📈"
            title="Doanh thu thực tế so với mục tiêu"
            type="line"
            series={[
              { name: 'Doanh thu thực tế', values: SERIES.actual, color: COLORS.blue },
              { name: 'Doanh thu mục tiêu', values: SERIES.target, color: COLORS.green },
            ]}
            unit="Tỷ đồng"
            range={chartRange}
            onRangeChange={onChartRangeChange}
          />
          <SvgChartCard
            icon="🪙"
            title="Dòng tiền thu – chi"
            type="bar"
            series={[
              { name: 'Dòng tiền thu', values: SERIES.cashIn, color: COLORS.green },
              { name: 'Dòng tiền chi', values: SERIES.cashOut, color: '#f87171' },
            ]}
            unit="Tỷ đồng"
            range={chartRange}
            onRangeChange={onChartRangeChange}
          />
        </div>

        <div className="grid gap-4 2xl:grid-cols-2">
          <SalesPerformanceCard currentUser={currentUser} users={hrUsers} />
          <ActivityLogCard
            activities={activities}
            limit={5}
            onViewAll={
              allowedModuleKeys.includes('reports') ? () => onNavigate('reports', 2) : undefined
            }
          />
        </div>
      </>
    );
  }

  /* ================= 2. PHÒNG KINH DOANH ================= */
  if (dept === 'Kinh doanh') {
    const openDeals = deals.filter((d) => d.stage < 3);
    const actions: QuickAction[] = [
      ...(allowedModuleKeys.includes('business')
        ? [
          {
            icon: '🤖',
            label: 'Tạo Báo giá AI',
            sub: 'BHLĐ chuẩn LASA (AMIS CRM & Excel)',
            onClick: () => onNavigate('business', 1),
            primary: true,
          },
          {
            icon: '📊',
            label: 'Tổng quan Kinh doanh',
            sub: 'KPI & hiệu suất bán hàng',
            onClick: () => onNavigate('business', 0),
          },
        ]
        : []),
      {
        icon: '📅',
        label: 'Xin nghỉ phép / Về sớm',
        sub: myPendingLeaves > 0 ? `${myPendingLeaves} đơn đang chờ duyệt` : 'Gửi đơn lên Ban giám đốc',
        onClick: openLeaveView,
      },
    ];

    return (
      <>
        <QuickActionBar department="Kinh doanh" actions={actions} />
        <KpiGrid
          list={[
            { label: 'Khách hàng', value: tables.customers.rows.length, icon: '👥', color: 'blue' },
            { label: 'Giá trị đơn hàng', value: vnd(totalCol('orders', 'value', (r) => r.status !== 'Đã hủy')), icon: '🛒', color: 'green' },
            { label: 'Cơ hội đang mở', value: openDeals.length, icon: '🎯', color: 'orange' },
            { label: 'Giá trị cơ hội mở', value: vnd(sum(openDeals, (d) => d.value)), icon: '💰', color: 'purple' },
          ]}
        />
        <div className="grid gap-4 xl:grid-cols-2">
          {currentUser.role === 'manager' ? (
            <SvgChartCard
              icon="📈"
              title="Doanh thu phòng Kinh doanh so với mục tiêu"
              type="line"
              series={[
                { name: 'Doanh thu thực tế', values: SERIES.actual, color: COLORS.blue },
                { name: 'Mục tiêu', values: SERIES.target, color: COLORS.green },
              ]}
              unit="Tỷ đồng"
              range={chartRange}
              onRangeChange={onChartRangeChange}
            />
          ) : (
            <ActivityLogCard activities={activities} limit={5} />
          )}
          <SalesPerformanceCard currentUser={currentUser} users={hrUsers} />
        </div>
        {currentUser.role === 'manager' && <ActivityLogCard activities={activities} limit={5} />}
      </>
    );
  }

  /* ================= 3. PHÒNG KẾ TOÁN ================= */
  if (dept === 'Kế toán') {
    const overdueDebts = tables.debts.rows.filter((r) => r.status === 'Quá hạn');
    const actions: QuickAction[] = [
      ...(allowedModuleKeys.includes('accounting')
        ? [
          {
            icon: '🪙',
            label: 'Quản lý Thu – Chi',
            sub: `${tables.vouchers.rows.length} phiếu thu chi`,
            onClick: () => onNavigate('accounting', 1),
            primary: true,
          },
          {
            icon: '🤝',
            label: `Công nợ (${overdueDebts.length} quá hạn)`,
            sub: 'Theo dõi phải thu & phải trả',
            onClick: () => onNavigate('accounting', 2),
          },
        ]
        : []),
      ...(allowedModuleKeys.includes('reports')
        ? [
          {
            icon: '📄',
            label: 'Xuất báo cáo CSV',
            sub: 'Dữ liệu tài chính & biểu đồ',
            onClick: () => onNavigate('reports', 0),
          },
        ]
        : []),
      {
        icon: '📅',
        label: 'Xin nghỉ phép / Về sớm',
        sub: myPendingLeaves > 0 ? `${myPendingLeaves} đơn đang chờ duyệt` : 'Gửi đơn lên Ban giám đốc',
        onClick: openLeaveView,
      },
    ];

    return (
      <>
        <QuickActionBar department="Kế toán" actions={actions} />
        <KpiGrid
          list={[
            { label: 'Tổng phiếu thu', value: vnd(totalCol('vouchers', 'value', (r) => r.type === 'Thu')), icon: '⬇️', color: 'green' },
            { label: 'Tổng phiếu chi', value: vnd(totalCol('vouchers', 'value', (r) => r.type === 'Chi')), icon: '⬆️', color: 'red' },
            { label: 'Phải thu còn lại', value: vnd(totalCol('debts', 'value', (r) => r.type === 'Phải thu' && r.status !== 'Đã thanh toán')), icon: '🤝', color: 'orange' },
            { label: 'Phải trả còn lại', value: vnd(totalCol('debts', 'value', (r) => r.type === 'Phải trả' && r.status !== 'Đã thanh toán')), icon: '🧾', color: 'purple' },
          ]}
        />
        <div className="grid gap-4 xl:grid-cols-2">
          <SvgChartCard
            icon="🪙"
            title="Dòng tiền thu – chi"
            type="bar"
            series={[
              { name: 'Thu', values: SERIES.cashIn, color: COLORS.green },
              { name: 'Chi', values: SERIES.cashOut, color: '#f87171' },
            ]}
            unit="Tỷ đồng"
            range={chartRange}
            onRangeChange={onChartRangeChange}
          />
          <div className="card">
            <CardHead icon="⚠️" title="Công nợ cần theo dõi" />
            <div className="overflow-x-auto">
              <table className="w-full text-[13px]">
                <thead>
                  <tr>
                    <th className="th">Đối tác</th>
                    <th className="th">Loại</th>
                    <th className="th">Số tiền</th>
                    <th className="th">Trạng thái</th>
                  </tr>
                </thead>
                <tbody>
                  {tables.debts.rows.slice(0, 5).map((r, i) => (
                    <tr key={i} className="hover:bg-slate-50">
                      <td className="td font-semibold">{r.partner}</td>
                      <td className="td">{r.type}</td>
                      <td className="td font-semibold">{vnd(r.value)}</td>
                      <td className="td">
                        <span className={`rounded-full px-2 py-0.5 text-xs font-medium ${statusTone(r.status)}`}>
                          {r.status}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </>
    );
  }

  /* ================= 4. PHÒNG KHO ================= */
  if (dept === 'Kho') {
    const lowStock = tables.products.rows.filter((r) => r.qty < r.min);
    const actions: QuickAction[] = [
      ...(allowedModuleKeys.includes('warehouse')
        ? [
          {
            icon: '🏷️',
            label: `Danh mục hàng hóa (${tables.products.rows.length})`,
            sub: 'Kiểm tra tồn kho & định mức',
            onClick: () => onNavigate('warehouse', 1),
            primary: true,
          },
          {
            icon: '🚚',
            label: 'Phiếu Nhập / Xuất kho',
            sub: `${tables.stockMoves.rows.length} phiếu gần đây`,
            onClick: () => onNavigate('warehouse', 2),
          },
        ]
        : []),
      ...(allowedModuleKeys.includes('reports')
        ? [
          {
            icon: '📄',
            label: 'Xuất báo cáo tồn kho',
            sub: 'Tải dữ liệu CSV',
            onClick: () => onNavigate('reports', 0),
          },
        ]
        : []),
      {
        icon: '📅',
        label: 'Xin nghỉ phép / Về sớm',
        sub: myPendingLeaves > 0 ? `${myPendingLeaves} đơn đang chờ duyệt` : 'Gửi đơn lên Ban giám đốc',
        onClick: openLeaveView,
      },
    ];

    return (
      <>
        <QuickActionBar department="Kho" actions={actions} />
        <KpiGrid
          list={[
            { label: 'Tổng mã hàng', value: tables.products.rows.length, icon: '🏷️', color: 'blue' },
            { label: 'Giá trị tồn kho', value: vnd(sum(tables.products.rows, (r) => r.qty * r.price)), icon: '📦', color: 'purple' },
            { label: 'Dưới tồn tối thiểu', value: lowStock.length, icon: '⚠️', color: 'red' },
            { label: 'Phiếu nhập xuất', value: tables.stockMoves.rows.length, icon: '🚚', color: 'green' },
          ]}
        />
        <div className="grid gap-4 xl:grid-cols-2">
          <SvgChartCard
            icon="📦"
            title="Giá trị tồn kho theo tháng"
            type="bar"
            series={[{ name: 'Tồn kho', values: SERIES.stock, color: COLORS.purple }]}
            unit="Tỷ đồng"
            range={chartRange}
            onRangeChange={onChartRangeChange}
          />
          <div className="card">
            <CardHead icon="⚠️" title="Hàng hóa cần nhập thêm" />
            <div className="overflow-x-auto">
              <table className="w-full text-[13px]">
                <thead>
                  <tr>
                    <th className="th">Mã</th>
                    <th className="th">Tên hàng</th>
                    <th className="th">Tồn</th>
                    <th className="th">Tối thiểu</th>
                  </tr>
                </thead>
                <tbody>
                  {lowStock.length === 0 ? (
                    <tr>
                      <td className="td text-center text-slate-500" colSpan={4}>
                        Đủ tồn kho an toàn
                      </td>
                    </tr>
                  ) : (
                    lowStock.map((r) => (
                      <tr key={r.sku}>
                        <td className="td">{r.sku}</td>
                        <td className="td font-semibold">{r.name}</td>
                        <td className="td font-bold text-red-500">{r.qty}</td>
                        <td className="td">{r.min}</td>
                      </tr>
                    ))
                  )}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </>
    );
  }

  /* ================= 5. PHÒNG NHÂN SỰ ================= */
  if (dept === 'Nhân sự') {
    const activeEmployees = hrUsers.filter((u) => u.employment_status !== 'Nghỉ việc');
    const totalPayroll = sum(activeEmployees, (u) => u.salary || 0);
    const probationCount = hrUsers.filter((u) => u.employment_status === 'Thử việc').length;
    const deptItems: [string, number, number][] = DEPARTMENTS.map((d) => {
      const c = hrUsers.filter((u) => u.department === d && u.employment_status !== 'Nghỉ việc').length;
      return [d, c, c];
    });

    const actions: QuickAction[] = [
      ...(allowedModuleKeys.includes('hr')
        ? [
          {
            icon: '👥',
            label: `Nhân viên & Tài khoản (${hrUsers.length})`,
            sub: 'Quản lý theo từng phòng ban',
            onClick: () => onNavigate('hr', 1),
            primary: true,
          },
          {
            icon: '📅',
            label: `Đơn nghỉ phép (${allPendingLeaves.length} chờ duyệt)`,
            sub: 'Theo dõi lịch nghỉ toàn công ty',
            onClick: () => onNavigate('hr', 2),
          },
        ]
        : []),
      ...(allowedModuleKeys.includes('reports')
        ? [
          {
            icon: '📄',
            label: 'Báo cáo & Nhật ký',
            sub: 'Xuất CSV nhân sự',
            onClick: () => onNavigate('reports', 0),
          },
        ]
        : []),
    ];

    return (
      <>
        <QuickActionBar department="Nhân sự" actions={actions} />
        <KpiGrid
          list={[
            { label: 'Tổng nhân sự', value: hrUsers.length, icon: '👥', color: 'blue' },
            { label: 'Quỹ lương thực tế', value: vnd(totalPayroll), icon: '💵', color: 'green' },
            { label: 'Đang thử việc', value: probationCount, icon: '🌱', color: 'orange' },
            { label: 'Đơn nghỉ chờ Ban GĐ duyệt', value: allPendingLeaves.length, icon: '📅', color: 'red' },
          ]}
        />
        <div className="grid gap-4 xl:grid-cols-2">
          <SvgChartCard
            icon="👥"
            title="Biến động nhân sự"
            type="line"
            series={[{ name: 'Nhân sự', values: SERIES.headcount, color: COLORS.blue }]}
            unit="Người"
            dp={0}
            range={chartRange}
            onRangeChange={onChartRangeChange}
          />
          <ProgressBarsCard icon="🏢" title="Cơ cấu nhân sự theo phòng ban" items={deptItems} />
        </div>
      </>
    );
  }

  /* ================= 6. PHÒNG MARKETING ================= */
  if (dept === 'Marketing') {
    const budget = totalCol('campaigns', 'budget');
    const leads = totalCol('campaigns', 'leads');
    const actions: QuickAction[] = [
      ...(allowedModuleKeys.includes('marketing')
        ? [
          {
            icon: '📣',
            label: `Chiến dịch (${tables.campaigns.rows.length})`,
            sub: 'Quản lý ngân sách & hiệu quả',
            onClick: () => onNavigate('marketing', 1),
            primary: true,
          },
        ]
        : []),
      ...(allowedModuleKeys.includes('reports')
        ? [
          {
            icon: '📄',
            label: 'Báo cáo Marketing',
            sub: 'Biểu đồ & xuất CSV',
            onClick: () => onNavigate('reports', 0),
          },
        ]
        : []),
      {
        icon: '📅',
        label: 'Xin nghỉ phép / Về sớm',
        sub: myPendingLeaves > 0 ? `${myPendingLeaves} đơn đang chờ duyệt` : 'Gửi đơn lên Ban giám đốc',
        onClick: openLeaveView,
      },
    ];

    return (
      <>
        <QuickActionBar department="Marketing" actions={actions} />
        <KpiGrid
          list={[
            { label: 'Tổng ngân sách', value: vnd(budget), icon: '💰', color: 'blue' },
            { label: 'Khách tiềm năng', value: leads.toLocaleString('vi-VN'), icon: '🧲', color: 'green' },
            { label: 'Chi phí mỗi khách', value: vnd(leads ? Math.round(budget / leads) : 0), icon: '🏷️', color: 'orange' },
            { label: 'Chiến dịch đang chạy', value: countRows('campaigns', (r) => r.status === 'Đang chạy'), icon: '🚀', color: 'purple' },
          ]}
        />
        <div className="grid gap-4 xl:grid-cols-2">
          <SvgChartCard
            icon="🧲"
            title="Khách tiềm năng theo tháng"
            type="bar"
            series={[{ name: 'Khách tiềm năng', values: SERIES.leads, color: COLORS.blue }]}
            unit="Khách"
            dp={0}
            range={chartRange}
            onRangeChange={onChartRangeChange}
          />
          <ProgressBarsCard
            icon="📣"
            title="Khách tiềm năng theo chiến dịch"
            items={tables.campaigns.rows.map((r) => [String(r.name), Number(r.leads), Number(r.leads)])}
          />
        </div>
      </>
    );
  }

  /* ================= 7. PHÒNG KỸ THUẬT / IT & MẶC ĐỊNH ================= */
  const techActions: QuickAction[] = [
    ...(allowedModuleKeys.includes('settings')
      ? [
        {
          icon: '🔌',
          label: 'Cấu hình AI & Mobile App',
          sub: `AI Engine: ${aiProvider.toUpperCase()}`,
          onClick: () => onNavigate('settings', 1),
          primary: true,
        },
      ]
      : []),
    ...(allowedModuleKeys.includes('reports')
      ? [
        {
          icon: '📝',
          label: 'Nhật ký hệ thống',
          sub: `${activities.length} hoạt động gần đây`,
          onClick: () => onNavigate('reports', 2),
        },
      ]
      : []),
    {
      icon: '📅',
      label: 'Xin nghỉ phép / Về sớm',
      sub: myPendingLeaves > 0 ? `${myPendingLeaves} đơn đang chờ duyệt` : 'Gửi đơn lên Ban giám đốc',
      onClick: openLeaveView,
    },
  ];

  return (
    <>
      <QuickActionBar department={dept} actions={techActions} />
      <KpiGrid
        list={[
          { label: 'AI Engine', value: aiProvider.toUpperCase(), icon: '🧠', color: 'blue' },
          { label: 'Phân hệ được cấp', value: allowedModuleKeys.length, icon: '🛡️', color: 'green' },
          { label: 'Nguồn quản trị', value: adminUrl ? 'Đã kết nối' : 'Mặc định', icon: '🌐', color: 'purple' },
          { label: 'Đơn nghỉ của tôi', value: myLeaves.length, icon: '📅', color: 'orange' },
        ]}
      />
      <div className="grid gap-4 xl:grid-cols-2">
        <ActivityLogCard activities={activities} limit={8} />
        <div className="card">
          <CardHead icon="🔌" title="Trạng thái hạ tầng & Kết nối" />
          <div className="space-y-2 text-sm text-slate-600">
            <div className="flex items-center justify-between rounded-lg bg-slate-50 px-3 py-2">
              <span>AI Engine xử lý báo giá</span>
              <b className="text-brand">{aiProvider.toUpperCase()}</b>
            </div>
            <div className="flex items-center justify-between rounded-lg bg-slate-50 px-3 py-2">
              <span>Nguồn quản trị sản phẩm</span>
              <b className="text-ink">{adminUrl || 'Mặc định'}</b>
            </div>
            <div className="flex items-center justify-between rounded-lg bg-slate-50 px-3 py-2">
              <span>Cơ sở dữ liệu tài khoản &amp; đơn nghỉ</span>
              <b className="text-green-600">SQLite Online</b>
            </div>
          </div>
        </div>
      </div>
    </>
  );
};
