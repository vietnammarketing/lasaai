import React, { useEffect, useMemo, useRef, useState } from 'react';
import {
  ChangePasswordModal,
  DEPARTMENTS,
  DEPARTMENT_META,
  ModuleOption,
  UserManagementCard,
} from './components/AccountModals';
import {
  ActivityLogCard,
  CardHead,
  CrudTableCard,
  KanbanPipeline,
  KpiGrid,
  ProgressBarsCard,
  SalesPerformanceCard,
  SvgChartCard,
  buildRealSalesPerf,
} from './components/AdminWidgets';
import { AiQuoteWorkspace } from './components/AiQuoteWorkspace';
import { CrmConnectModal } from './components/CrmConnectModal';
import {
  DepartmentDashboard,
  getDepartmentDashboardSubtitle,
} from './components/DepartmentDashboard';
import {
  LeaveManagementCard,
  MyLeaveModal,
  canApproveLeaves,
} from './components/LeaveManagement';
import { LoginScreen } from './components/LoginScreen';
import {
  ActivityEntry,
  COLORS,
  CompanySettings,
  DEFAULT_COMPANY_SETTINGS,
  DealItem,
  INITIAL_ACTIVITIES,
  INITIAL_DEALS,
  REPORT_LIST,
  SERIES,
  TableDef,
  TableId,
  createInitialTables,
  exportCsv,
  pct,
  sum,
  vnd,
} from './data/centerLasaData';
import { HERO_BANNER_SRC } from './data/heroBanner';
import {
  fetchCrmStatusApi,
  fetchLeavesApi,
  fetchMeApi,
  fetchSystemStatus,
  fetchUsersApi,
  getApiBase,
  getApiToken,
  logoutApi,
  setApiBaseOverride,
  setApiToken,
} from './services/api';
import type { CrmSessionStatus, LeaveRequest, UserAccount } from './types/api';

type ModuleKey =
  | 'overview'
  | 'board'
  | 'business'
  | 'accounting'
  | 'warehouse'
  | 'hr'
  | 'marketing'
  | 'reports'
  | 'settings';

interface ModuleMeta {
  icon: string;
  name: string;
  title?: string;
  sub: string;
  tabs: string[];
}

const MODULE_META: Record<ModuleKey, ModuleMeta> = {
  overview: {
    icon: '🏠',
    name: 'Tổng quan',
    sub: 'Dưới đây là tổng quan doanh thu, dòng tiền và tình hình tài chính của LASA - AI CENTER.',
    tabs: ['Tổng quan'],
  },
  board: {
    icon: '👔',
    name: 'Ban giám đốc',
    sub: 'Mục tiêu, phê duyệt và công việc điều hành.',
    tabs: ['Điều hành', 'Phê duyệt', 'Công việc'],
  },
  marketing: {
    icon: '📣',
    name: 'Marketing',
    sub: 'Chiến dịch, ngân sách và khách hàng tiềm năng.',
    tabs: ['Tổng quan', 'Chiến dịch'],
  },
  business: {
    icon: '📊',
    name: 'Kinh doanh',
    sub: 'Tổng quan hiệu suất và 8 kỹ năng AI nghiệp vụ Kinh doanh (Báo giá, Đơn hàng, Hợp đồng, Công nợ).',
    tabs: ['Tổng quan', '🤖 Trợ lý AI Kinh doanh'],
  },
  accounting: {
    icon: '🪙',
    name: 'Kế toán',
    sub: 'Thu chi, công nợ và dòng tiền.',
    tabs: ['Tổng quan', 'Thu chi', 'Công nợ'],
  },
  warehouse: {
    icon: '📦',
    name: 'Kho',
    sub: 'Tồn kho, nhập xuất và cảnh báo thiếu hàng.',
    tabs: ['Tổng quan', 'Hàng hóa', 'Nhập / Xuất'],
  },
  hr: {
    icon: '👥',
    name: 'Nhân sự',
    sub: 'Hồ sơ nhân viên, lương, tài khoản đăng nhập, phân quyền module và nghỉ phép.',
    tabs: ['Tổng quan', 'Nhân viên & Tài khoản', 'Nghỉ phép'],
  },
  reports: {
    icon: '📄',
    name: 'Báo cáo',
    sub: 'Xem biểu đồ tổng hợp và tải dữ liệu.',
    tabs: ['Tải báo cáo', 'Biểu đồ', 'Nhật ký hoạt động'],
  },
  settings: {
    icon: '⚙️',
    name: 'Cài đặt',
    sub: 'Thông tin công ty và cấu hình kết nối AI / Mobile App.',
    tabs: ['Công ty', 'Kết nối AI & Mobile'],
  },
};

const ALL_MODULE_KEYS = Object.keys(MODULE_META) as ModuleKey[];
const ALL_MODULE_OPTIONS: ModuleOption[] = ALL_MODULE_KEYS.map((k) => ({
  key: k,
  icon: MODULE_META[k].icon,
  name: MODULE_META[k].name,
}));

function getInitials(name: string): string {
  const words = name.trim().split(/\s+/).filter(Boolean);
  if (words.length === 0) return 'LA';
  if (words.length === 1) return words[0].slice(0, 2).toUpperCase();
  return (words[words.length - 2][0] + words[words.length - 1][0]).toUpperCase();
}

function parseHash(): { mod: ModuleKey; tab: number } {
  const raw = window.location.hash.replace(/^#/, '');
  if (!raw) return { mod: 'overview', tab: 0 };
  const [m, t] = raw.split('/');
  const mod = (m in MODULE_META ? m : 'overview') as ModuleKey;
  const maxTabs = MODULE_META[mod].tabs.length;
  const tabNum = Number(t);
  return { mod, tab: !Number.isNaN(tabNum) && tabNum >= 0 && tabNum < maxTabs ? tabNum : 0 };
}

/** Demo giai đoạn 1: menu chỉ còn các nhóm này. Đổi thành null để hiện lại toàn bộ menu. */
const DEMO_SKILL_GROUPS: string[] | null = ['bao_gia', 'kho_hang'];

const ALL_SKILL_GROUPS = [
  {
    id: 'bao_gia',
    icon: '💼',
    label: 'Báo giá',
    items: [
      { id: 'lasa-bao-gia-khach-truc-tiep', label: 'Báo giá SDTT' },
      { id: 'lasa-bao-gia-khach-thuong-mai', label: 'Báo giá TM' },
      { id: 'lasa-bao-gia-khach-le', label: 'Báo giá Khách lẻ' },
    ],
  },
  {
    id: 'don_hang',
    icon: '📦',
    label: 'Đơn hàng',
    items: [
      { id: 'lasa-len-don-ban-tieu-chuan', label: 'Lên đơn bán tiêu chuẩn' },
      { id: 'lasa-len-don-ban-vtp', label: 'Lên đơn bán VTP' },
      { id: 'lasa-len-don-vtp-khach-tao', label: 'Đơn VTP khách tạo' },
    ],
  },
  {
    id: 'hop_dong',
    icon: '📑',
    label: 'Hợp đồng',
    items: [
      { id: 'lap-hdnt-lasa', label: 'Hợp đồng nguyên tắc' },
      { id: 'lap-hop-dong-mua-ban-lasa', label: 'Hợp đồng mua bán' },
    ],
  },
  {
    id: 'cong_no',
    icon: '💰',
    label: 'Đối chiếu công nợ',
    items: [
      { id: 'lasa-doi-chieu-cong-no', label: 'Đối chiếu công nợ' },
    ],
  },
  {
    id: 'kho_hang',
    icon: '🏭',
    label: 'Kho hàng',
    items: [
      { id: 'lasa-kiem-tra-ton-kho-va-hang-nk', label: 'Kiểm tra tồn kho và hàng NK' },
    ],
  },
  {
    id: 'khach_hang',
    icon: '👤',
    label: 'Khách hàng',
    items: [
      { id: 'lasa-tao-khach-hang-moi-crm', label: 'Tạo khách hàng mới CRM' },
    ],
  },
] as const;

const BUSINESS_SKILL_TREE = ALL_SKILL_GROUPS.filter((g) => !DEMO_SKILL_GROUPS || DEMO_SKILL_GROUPS.includes(g.id));

function knownBusinessSkill(id: string) {
  return BUSINESS_SKILL_TREE.some(group => group.items.some(item => item.id === id));
}

function linkedBusinessSkill() {
  const [area, tab, id] = window.location.hash.split('/');
  return area === '#business' && tab === '1' && id && knownBusinessSkill(id) ? id : null;
}

export const App: React.FC = () => {
  const [authChecking, setAuthChecking] = useState<boolean>(() => Boolean(getApiToken()));
  const [currentUser, setCurrentUser] = useState<UserAccount | null>(null);

  const initialNav = parseHash();
  const [mod, setMod] = useState<ModuleKey>(initialNav.mod);
  const [tab, setTab] = useState<number>(initialNav.tab);
  const [businessSkillId, setBusinessSkillId] = useState<string>(() => {
    const linked = linkedBusinessSkill();
    if (linked) return linked;
    try {
      const saved = sessionStorage.getItem('lasa-business-skill');
      if (saved && knownBusinessSkill(saved)) return saved;
    } catch {}
    return 'lasa-bao-gia-khach-truc-tiep';
  });
  useEffect(() => {
    const followLink = () => {
      const linked = linkedBusinessSkill();
      if (linked) {
        setBusinessSkillId(linked);
        setMod('business');
        setTab(1);
      }
    };
    window.addEventListener('hashchange', followLink);
    return () => window.removeEventListener('hashchange', followLink);
  }, []);
  useEffect(() => {
    if (mod !== 'business' || tab !== 1) return;
    try {
      window.history.replaceState(null, '', '#business/1/' + businessSkillId);
      sessionStorage.setItem('lasa-business-skill', businessSkillId);
    } catch {}
  }, [mod, tab, businessSkillId]);
  const [expandedSkillGroups, setExpandedSkillGroups] = useState<Record<string, boolean>>(() =>
    Object.fromEntries((DEMO_SKILL_GROUPS || []).map((id) => [id, true])),
  );
  const [managerBizExpanded, setManagerBizExpanded] = useState<boolean>(false);

  const [desktopSidebarOpen, setDesktopSidebarOpen] = useState(true);
  const [mobileDrawerOpen, setMobileDrawerOpen] = useState(false);
  const [noticesOpen, setNoticesOpen] = useState(false);
  const [accountMenuOpen, setAccountMenuOpen] = useState(false);
  const [changePassOpen, setChangePassOpen] = useState(false);
  const [myLeaveOpen, setMyLeaveOpen] = useState(false);
  const [crmModalOpen, setCrmModalOpen] = useState(false);
  const [crmStatus, setCrmStatus] = useState<CrmSessionStatus | null>(null);

  const [dateFrom, setDateFrom] = useState('2025-01-01');
  const [dateTo, setDateTo] = useState('2025-01-20');
  const [chartRange, setChartRange] = useState<number>(6);

  const [tables, setTables] = useState<Record<TableId, TableDef>>(() => createInitialTables());
  const [deals, setDeals] = useState<DealItem[]>(INITIAL_DEALS);
  const [activities, setActivities] = useState<ActivityEntry[]>(INITIAL_ACTIVITIES);
  const [companySettings, setCompanySettings] =
    useState<CompanySettings>(DEFAULT_COMPANY_SETTINGS);
  const [serverUrlInput, setServerUrlInput] = useState<string>(() => getApiBase());

  const [aiProvider, setAiProvider] = useState<string>('codex');
  const [adminUrl, setAdminUrl] = useState<string>('');
  const [hrUsers, setHrUsers] = useState<UserAccount[]>([]);
  const [leaves, setLeaves] = useState<LeaveRequest[]>([]);
  const [leavesLoading, setLeavesLoading] = useState<boolean>(false);
  const [toastMsg, setToastMsg] = useState<string>('');
  const toastTimerRef = useRef<number | null>(null);
  const bellRef = useRef<HTMLDivElement | null>(null);
  const accountRef = useRef<HTMLDivElement | null>(null);

  const showToast = (msg: string) => {
    setToastMsg(msg);
    if (toastTimerRef.current) window.clearTimeout(toastTimerRef.current);
    toastTimerRef.current = window.setTimeout(() => setToastMsg(''), 2600);
  };

  const logActivity = (text: string, icon = '📝') => {
    const time = new Date().toTimeString().slice(0, 5);
    const actor = currentUser?.full_name || 'Hệ thống';
    setActivities((prev) => [{ time, icon, text, actor }, ...prev]);
  };

  // Kiểm tra phiên đăng nhập khi khởi động
  useEffect(() => {
    const tok = getApiToken();
    if (!tok) {
      setAuthChecking(false);
      return;
    }
    fetchMeApi()
      .then((u) => {
        setCurrentUser(u);
      })
      .catch(() => {
        setApiToken('');
        setCurrentUser(null);
      })
      .finally(() => setAuthChecking(false));
  }, []);

  // Lắng nghe sự kiện hết hạn phiên (401)
  useEffect(() => {
    const onUnauthorized = () => {
      setApiToken('');
      setCurrentUser(null);
    };
    window.addEventListener('lasaai:unauthorized', onUnauthorized);
    return () => window.removeEventListener('lasaai:unauthorized', onUnauthorized);
  }, []);

  const reloadLeaves = () => {
    setLeavesLoading(true);
    fetchLeavesApi()
      .then((list) => setLeaves(list))
      .catch(() => { })
      .finally(() => setLeavesLoading(false));
  };

  // Nạp thông tin AI hệ thống, nhân sự & đơn nghỉ phép thật từ SQLite sau khi đã đăng nhập
  useEffect(() => {
    if (!currentUser) return;
    fetchSystemStatus()
      .then((res) => {
        setAiProvider(res.ai_provider);
        setAdminUrl(res.admin_url);
      })
      .catch(() => { });
    if (
      currentUser.role === 'admin' ||
      currentUser.allowed_modules.includes('hr') ||
      currentUser.allowed_modules.includes('board') ||
      (currentUser.role === 'manager' && currentUser.allowed_modules.includes('business'))
    ) {
      fetchUsersApi()
        .then((list) => setHrUsers(list))
        .catch(() => { });
    }
    reloadLeaves();
    fetchCrmStatusApi()
      .then((st) => setCrmStatus(st))
      .catch(() => { });
  }, [currentUser]);

  // Danh sách module tài khoản hiện tại được phép truy cập
  const allowedModuleKeys = useMemo<ModuleKey[]>(() => {
    if (!currentUser) return [];
    if (currentUser.role === 'admin') return ALL_MODULE_KEYS;
    const filtered = ALL_MODULE_KEYS.filter((k) => currentUser.allowed_modules.includes(k));
    return filtered.length > 0 ? filtered : ['overview'];
  }, [currentUser]);

  // Nếu module đang mở không nằm trong danh sách được cấp quyền -> tự chuyển về module đầu tiên được phép
  useEffect(() => {
    if (currentUser && allowedModuleKeys.length > 0 && !allowedModuleKeys.includes(mod)) {
      setMod(allowedModuleKeys[0]);
      setTab(0);
    }
  }, [currentUser, allowedModuleKeys, mod]);

  // Demo: Tổng quan đang ẩn nên mở thẳng khung chat Kinh doanh
  const demoMenu = !!DEMO_SKILL_GROUPS && allowedModuleKeys.includes('business');
  useEffect(() => {
    if (demoMenu && (mod === 'overview' || (mod === 'business' && tab !== 1))) {
      setMod('business');
      setTab(1);
    }
  }, [demoMenu, mod, tab]);

  useEffect(() => {
    const handleDocClick = (e: MouseEvent) => {
      const target = e.target as Node;
      if (bellRef.current && !bellRef.current.contains(target)) {
        setNoticesOpen(false);
      }
      if (accountRef.current && !accountRef.current.contains(target)) {
        setAccountMenuOpen(false);
      }
    };
    document.addEventListener('click', handleDocClick);
    return () => document.removeEventListener('click', handleDocClick);
  }, []);

  const navigate = (nextMod: ModuleKey, nextTab = 0) => {
    if (!allowedModuleKeys.includes(nextMod)) {
      showToast('⚠️ Tài khoản của bạn chưa được cấp quyền truy cập phân hệ này.');
      return;
    }
    const validTab = MODULE_META[nextMod].tabs[nextTab] ? nextTab : 0;
    setMod(nextMod);
    setTab(validTab);
    setMobileDrawerOpen(false);
    setNoticesOpen(false);
    setAccountMenuOpen(false);
    try {
      const suffix = nextMod === 'business' && validTab === 1 ? '/' + businessSkillId : '';
      window.history.replaceState(null, '', `#${nextMod}/${validTab}${suffix}`);
    } catch { }
    window.scrollTo(0, 0);
  };

  const handleLogout = async () => {
    setAccountMenuOpen(false);
    await logoutApi();
    setCurrentUser(null);
  };

  // Chỉ hiển thị thông báo thuộc các module mà tài khoản được phép xem
  const notices = useMemo(() => {
    const list: { mod: ModuleKey; tab: number; text: string }[] = [];
    if (allowedModuleKeys.includes('board')) {
      tables.approvals.rows
        .filter((r) => r.status === 'Chờ duyệt')
        .forEach((r) => list.push({ mod: 'board', tab: 1, text: `Chờ duyệt: ${r.title}` }));
    }
    if (allowedModuleKeys.includes('accounting')) {
      tables.debts.rows
        .filter((r) => r.status === 'Quá hạn')
        .forEach((r) => list.push({ mod: 'accounting', tab: 2, text: `Công nợ quá hạn: ${r.partner}` }));
    }
    if (allowedModuleKeys.includes('warehouse')) {
      tables.products.rows
        .filter((r) => r.qty < r.min)
        .forEach((r) => list.push({ mod: 'warehouse', tab: 1, text: `Sắp hết hàng: ${r.name}` }));
    }
    if (canApproveLeaves(currentUser) || allowedModuleKeys.includes('hr')) {
      leaves
        .filter((l) => l.status === 'Chờ duyệt')
        .forEach((l) =>
          list.push({
            mod: allowedModuleKeys.includes('board') ? 'board' : 'hr',
            tab: allowedModuleKeys.includes('board') ? 1 : 2,
            text: `Đơn nghỉ phép chờ duyệt: ${l.full_name} (${l.department})`,
          }),
        );
    }
    return list;
  }, [tables, leaves, currentUser, allowedModuleKeys]);

  if (authChecking) {
    return (
      <div className="login-page">
        <div className="rounded-2xl bg-white px-6 py-4 text-sm font-semibold text-ink shadow-xl">
          Đang kiểm tra phiên đăng nhập LASA - AI CENTER...
        </div>
      </div>
    );
  }

  if (!currentUser) {
    return (
      <LoginScreen
        onLoginSuccess={(user) => {
          setCurrentUser(user);
          const firstMod =
            user.role === 'admin'
              ? 'overview'
              : ((ALL_MODULE_KEYS.find((k) => user.allowed_modules.includes(k)) ||
                'overview') as ModuleKey);
          const openSkill = linkedBusinessSkill() && (user.role === 'admin' || user.allowed_modules.includes('business'));
          setMod(openSkill ? 'business' : firstMod);
          setTab(openSkill ? 1 : 0);
          showToast(`Xin chào, ${user.full_name}!`);
        }}
      />
    );
  }

  const countRows = (id: TableId, pred: (r: Record<string, any>) => boolean) =>
    tables[id].rows.filter(pred).length;

  const totalCol = (
    id: TableId,
    key: string,
    pred: (r: Record<string, any>) => boolean = () => true,
  ) => sum(tables[id].rows.filter(pred), (r) => Number(r[key] || 0));

  const handleSaveRow = (tableId: TableId, row: Record<string, any>, editIndex?: number) => {
    setTables((prev) => {
      const target = prev[tableId];
      const nextRows =
        editIndex === undefined
          ? [row, ...target.rows]
          : target.rows.map((r, idx) => (idx === editIndex ? row : r));
      return { ...prev, [tableId]: { ...target, rows: nextRows } };
    });
    const firstVal = Object.values(row)[0];
    logActivity(
      `${editIndex === undefined ? 'Thêm' : 'Cập nhật'} ${tables[tableId].title.toLowerCase()}: ${firstVal}`,
    );
    showToast('Đã lưu');
  };

  const handleDeleteRow = (tableId: TableId, index: number) => {
    const firstVal = Object.values(tables[tableId].rows[index] || {})[0];
    setTables((prev) => {
      const target = prev[tableId];
      return {
        ...prev,
        [tableId]: { ...target, rows: target.rows.filter((_, idx) => idx !== index) },
      };
    });
    logActivity(`Xóa ${tables[tableId].title.toLowerCase()}: ${firstVal}`, '🗑️');
    showToast('Đã xóa');
  };

  const handleMoveDeal = (dealIdx: number, newStage: number) => {
    setDeals((prev) => prev.map((d, i) => (i === dealIdx ? { ...d, stage: newStage } : d)));
  };

  const toggleMenu = () => {
    if (window.innerWidth >= 1024) {
      setDesktopSidebarOpen((v) => !v);
    } else {
      setMobileDrawerOpen((v) => !v);
    }
  };

  const currentMeta = MODULE_META[mod];
  const heroTitle =
    mod === 'overview'
      ? `Chào mừng trở lại, ${currentUser.full_name}!`
      : currentMeta.title || currentMeta.name;
  const heroSub =
    mod === 'overview'
      ? getDepartmentDashboardSubtitle(currentUser)
      : currentMeta.sub;

  /* ================= RENDER ACTIVE VIEW ================= */
  const renderView = () => {
    if (mod === 'overview') {
      return (
        <DepartmentDashboard
          currentUser={currentUser}
          allowedModuleKeys={allowedModuleKeys}
          tables={tables}
          deals={deals}
          hrUsers={hrUsers}
          leaves={leaves}
          activities={activities}
          aiProvider={aiProvider}
          adminUrl={adminUrl}
          chartRange={chartRange}
          onChartRangeChange={setChartRange}
          onNavigate={navigate}
          onOpenMyLeaves={() => setMyLeaveOpen(true)}
        />
      );
    }

    if (mod === 'board') {
      if (tab === 1) {
        return (
          <div className="space-y-4">
            <LeaveManagementCard
              currentUser={currentUser}
              leaves={leaves}
              loading={leavesLoading}
              mode="board_pending"
              onLeavesChanged={setLeaves}
              onReload={reloadLeaves}
              onToast={showToast}
              onLogActivity={logActivity}
            />
            <CrudTableCard
              tableId="approvals"
              table={tables.approvals}
              onSaveRow={handleSaveRow}
              onDeleteRow={handleDeleteRow}
            />
          </div>
        );
      }
      if (tab === 2) {
        return (
          <CrudTableCard
            tableId="tasks"
            table={tables.tasks}
            onSaveRow={handleSaveRow}
            onDeleteRow={handleDeleteRow}
          />
        );
      }
      return (
        <>
          <KpiGrid
            list={[
              { label: 'Đạt mục tiêu doanh thu', value: pct(SERIES.actual[5], SERIES.target[5]), icon: '🎯', color: 'blue' },
              {
                label: 'Đề xuất & đơn nghỉ chờ duyệt',
                value:
                  countRows('approvals', (r) => r.status === 'Chờ duyệt') +
                  leaves.filter((l) => l.status === 'Chờ duyệt').length,
                icon: '⏳',
                color: 'orange',
              },
              { label: 'Giá trị chờ duyệt', value: vnd(totalCol('approvals', 'value', (r) => r.status === 'Chờ duyệt')), icon: '💰', color: 'purple' },
              { label: 'Việc chưa xong', value: countRows('tasks', (r) => r.status !== 'Hoàn thành'), icon: '📌', color: 'red' },
            ]}
          />
          <div className="grid gap-4 xl:grid-cols-2">
            <SvgChartCard
              icon="📈"
              title="Doanh thu so với mục tiêu"
              type="line"
              series={[
                { name: 'Thực tế', values: SERIES.actual, color: COLORS.blue },
                { name: 'Mục tiêu', values: SERIES.target, color: COLORS.green },
              ]}
              unit="Tỷ đồng"
              range={chartRange}
              onRangeChange={setChartRange}
            />
            <ProgressBarsCard
              icon="🏆"
              title="Đóng góp doanh số (Phòng Kinh doanh)"
              items={buildRealSalesPerf(hrUsers).map(({ user, salesM }) => [
                user.full_name,
                salesM,
                vnd(salesM * 1e6),
              ])}
            />
          </div>
        </>
      );
    }

    if (mod === 'business') {
      if (tab === 1) {
        return (
          <AiQuoteWorkspace
            currentUser={currentUser}
            crmStatus={crmStatus}
            onOpenCrmModal={() => setCrmModalOpen(true)}
            aiProvider={aiProvider}
            adminUrl={adminUrl}
            onLogActivity={logActivity}
            onToast={showToast}
            selectedSkillId={businessSkillId}
            onSelectSkillId={setBusinessSkillId}
          />
        );
      }
      if (tab === 2) {
        return (
          <CrudTableCard
            tableId="customers"
            table={tables.customers}
            onSaveRow={handleSaveRow}
            onDeleteRow={handleDeleteRow}
            extraRight={
              <button type="button" className="ghost" onClick={() => navigate('business', 1)}>
                🤖 Tạo báo giá AI
              </button>
            }
          />
        );
      }
      if (tab === 3) {
        return (
          <CrudTableCard
            tableId="orders"
            table={tables.orders}
            onSaveRow={handleSaveRow}
            onDeleteRow={handleDeleteRow}
          />
        );
      }
      if (tab === 4) {
        return <KanbanPipeline deals={deals} onMoveDeal={handleMoveDeal} />;
      }
      const openDeals = deals.filter((d) => d.stage < 3);
      return (
        <>
          <KpiGrid
            list={[
              { label: 'Khách hàng', value: tables.customers.rows.length, icon: '👥', color: 'blue' },
              { label: 'Giá trị đơn hàng', value: vnd(totalCol('orders', 'value', (r) => r.status !== 'Đã hủy')), icon: '🛒', color: 'green' },
              { label: 'Cơ hội đang mở', value: openDeals.length, icon: '🎯', color: 'orange' },
              { label: 'Giá trị cơ hội mở', value: vnd(sum(openDeals, (d) => d.value)), icon: '💰', color: 'purple' },
            ]}
          />
          <SalesPerformanceCard currentUser={currentUser} users={hrUsers} />
        </>
      );
    }

    if (mod === 'accounting') {
      if (tab === 1) {
        return (
          <CrudTableCard
            tableId="vouchers"
            table={tables.vouchers}
            onSaveRow={handleSaveRow}
            onDeleteRow={handleDeleteRow}
          />
        );
      }
      if (tab === 2) {
        return (
          <CrudTableCard
            tableId="debts"
            table={tables.debts}
            onSaveRow={handleSaveRow}
            onDeleteRow={handleDeleteRow}
          />
        );
      }
      return (
        <>
          <KpiGrid
            list={[
              { label: 'Phiếu thu', value: vnd(totalCol('vouchers', 'value', (r) => r.type === 'Thu')), icon: '⬇️', color: 'green' },
              { label: 'Phiếu chi', value: vnd(totalCol('vouchers', 'value', (r) => r.type === 'Chi')), icon: '⬆️', color: 'red' },
              { label: 'Phải thu còn lại', value: vnd(totalCol('debts', 'value', (r) => r.type === 'Phải thu' && r.status !== 'Đã thanh toán')), icon: '🤝', color: 'orange' },
              { label: 'Phải trả còn lại', value: vnd(totalCol('debts', 'value', (r) => r.type === 'Phải trả' && r.status !== 'Đã thanh toán')), icon: '🧾', color: 'purple' },
            ]}
          />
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
            onRangeChange={setChartRange}
          />
        </>
      );
    }

    if (mod === 'warehouse') {
      if (tab === 1) {
        return (
          <CrudTableCard
            tableId="products"
            table={tables.products}
            onSaveRow={handleSaveRow}
            onDeleteRow={handleDeleteRow}
          />
        );
      }
      if (tab === 2) {
        return (
          <CrudTableCard
            tableId="stockMoves"
            table={tables.stockMoves}
            onSaveRow={handleSaveRow}
            onDeleteRow={handleDeleteRow}
          />
        );
      }
      const lowStock = tables.products.rows.filter((r) => r.qty < r.min);
      return (
        <>
          <KpiGrid
            list={[
              { label: 'Mã hàng', value: tables.products.rows.length, icon: '🏷️', color: 'blue' },
              { label: 'Giá trị tồn (danh sách)', value: vnd(sum(tables.products.rows, (r) => r.qty * r.price)), icon: '📦', color: 'purple' },
              { label: 'Dưới tồn tối thiểu', value: lowStock.length, icon: '⚠️', color: 'red' },
              { label: 'Phiếu nhập xuất', value: tables.stockMoves.rows.length, icon: '🚚', color: 'green' },
            ]}
          />
          <div className="grid gap-4 xl:grid-cols-2">
            <SvgChartCard
              icon="📦"
              title="Giá trị tồn kho toàn công ty"
              type="bar"
              series={[{ name: 'Tồn kho', values: SERIES.stock, color: COLORS.purple }]}
              unit="Tỷ đồng"
              range={chartRange}
              onRangeChange={setChartRange}
            />
            <div className="card">
              <CardHead icon="⚠️" title="Cần nhập thêm" />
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
                          <td className="td">{r.name}</td>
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

    if (mod === 'hr') {
      if (tab === 1) {
        return (
          <UserManagementCard
            currentUser={currentUser}
            allModules={ALL_MODULE_OPTIONS}
            onUsersSynced={setHrUsers}
            onCurrentUserUpdated={setCurrentUser}
            onToast={showToast}
            onLogActivity={logActivity}
          />
        );
      }
      if (tab === 2) {
        return (
          <LeaveManagementCard
            currentUser={currentUser}
            leaves={leaves}
            loading={leavesLoading}
            mode="full"
            onLeavesChanged={setLeaves}
            onReload={reloadLeaves}
            onToast={showToast}
            onLogActivity={logActivity}
          />
        );
      }
      const activeEmployees = hrUsers.filter((u) => u.employment_status !== 'Nghỉ việc');
      const totalPayroll = sum(activeEmployees, (u) => u.salary || 0);
      const probationCount = hrUsers.filter((u) => u.employment_status === 'Thử việc').length;
      const pendingLeavesCount = leaves.filter((l) => l.status === 'Chờ duyệt').length;
      const deptItems: [string, number, number][] = DEPARTMENTS.map((d) => {
        const c = hrUsers.filter((u) => u.department === d && u.employment_status !== 'Nghỉ việc').length;
        return [d, c, c];
      });
      return (
        <>
          <KpiGrid
            list={[
              { label: 'Tổng nhân sự & tài khoản', value: hrUsers.length, icon: '👥', color: 'blue' },
              { label: 'Quỹ lương thực tế', value: vnd(totalPayroll), icon: '💵', color: 'green' },
              { label: 'Đang thử việc', value: probationCount, icon: '🌱', color: 'orange' },
              { label: 'Đơn phép chờ Ban GĐ duyệt', value: pendingLeavesCount, icon: '📅', color: 'red' },
            ]}
          />
          <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-3">
            {DEPARTMENTS.map((dept) => {
              const members = hrUsers.filter((u) => (u.department || 'Kinh doanh') === dept);
              const active = members.filter((u) => u.employment_status !== 'Nghỉ việc');
              const payroll = sum(active, (u) => u.salary || 0);
              const meta = DEPARTMENT_META[dept];
              return (
                <div key={dept} className="card flex flex-col justify-between gap-2">
                  <div className="flex items-start justify-between gap-2">
                    <div>
                      <p className="font-bold text-ink">
                        {meta?.icon || '🏢'} {dept}
                      </p>
                      <p className="text-xs text-slate-500">{meta?.desc || 'Phòng ban'}</p>
                    </div>
                    {meta?.isApprover && (
                      <span className="rounded-full bg-blue-100 px-2 py-0.5 text-[11px] font-semibold text-blue-700">
                        👑 Duyệt đơn
                      </span>
                    )}
                  </div>
                  <div className="flex items-center justify-between border-t border-slate-200 pt-2 text-xs">
                    <span className="text-slate-600">
                      Nhân sự: <b className="text-ink">{active.length}</b>
                    </span>
                    <span className="font-semibold text-brand">{vnd(payroll)}</span>
                  </div>
                </div>
              );
            })}
          </div>
          <div className="grid gap-4 xl:grid-cols-2">
            <SvgChartCard
              icon="👥"
              title="Biến động nhân sự"
              type="line"
              series={[{ name: 'Nhân sự', values: SERIES.headcount, color: COLORS.blue }]}
              unit="Người"
              dp={0}
              range={chartRange}
              onRangeChange={setChartRange}
            />
            <ProgressBarsCard
              icon="🏢"
              title="Cơ cấu nhân sự theo phòng ban"
              items={deptItems}
            />
          </div>
        </>
      );
    }

    if (mod === 'marketing') {
      if (tab === 1) {
        return (
          <CrudTableCard
            tableId="campaigns"
            table={tables.campaigns}
            onSaveRow={handleSaveRow}
            onDeleteRow={handleDeleteRow}
          />
        );
      }
      const budget = totalCol('campaigns', 'budget');
      const leads = totalCol('campaigns', 'leads');
      return (
        <>
          <KpiGrid
            list={[
              { label: 'Tổng ngân sách', value: vnd(budget), icon: '💰', color: 'blue' },
              { label: 'Khách tiềm năng', value: leads.toLocaleString('vi-VN'), icon: '🧲', color: 'green' },
              { label: 'Chi phí mỗi khách', value: vnd(leads ? Math.round(budget / leads) : 0), icon: '🏷️', color: 'orange' },
              { label: 'Đang chạy', value: countRows('campaigns', (r) => r.status === 'Đang chạy'), icon: '🚀', color: 'purple' },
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
              onRangeChange={setChartRange}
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

    if (mod === 'reports') {
      if (tab === 1) {
        return (
          <div className="grid gap-4 xl:grid-cols-2">
            <SvgChartCard
              icon="📈"
              title="Doanh thu"
              type="line"
              series={[
                { name: 'Thực tế', values: SERIES.actual, color: COLORS.blue },
                { name: 'Mục tiêu', values: SERIES.target, color: COLORS.green },
              ]}
              unit="Tỷ đồng"
              range={chartRange}
              onRangeChange={setChartRange}
            />
            <SvgChartCard
              icon="🪙"
              title="Thu – chi"
              type="bar"
              series={[
                { name: 'Thu', values: SERIES.cashIn, color: COLORS.green },
                { name: 'Chi', values: SERIES.cashOut, color: '#f87171' },
              ]}
              unit="Tỷ đồng"
              range={chartRange}
              onRangeChange={setChartRange}
            />
          </div>
        );
      }
      if (tab === 2) {
        return <ActivityLogCard activities={activities} />;
      }
      return (
        <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-3">
          {REPORT_LIST.map(([name, tId]) => (
            <div key={tId} className="card flex items-center justify-between gap-3">
              <div>
                <p className="font-bold">{name}</p>
                <p className="text-sm text-slate-500">{tables[tId].rows.length} dòng dữ liệu</p>
              </div>
              <button
                type="button"
                className="btn"
                onClick={() =>
                  exportCsv(
                    tId,
                    tables[tId].cols.map((c) => c.label),
                    tables[tId].rows.map((r) => tables[tId].cols.map((c) => r[c.key])),
                  )
                }
              >
                ⬇ CSV
              </button>
            </div>
          ))}
        </div>
      );
    }

    // settings: Tab 0 = Công ty, Tab 1 = Kết nối AI & Mobile
    if (tab === 1) {
      return (
        <div className="card grid max-w-xl gap-3">
          <CardHead icon="🔌" title="Kết nối AI Backend & Mobile App" />
          <p className="text-sm text-slate-600">
            Bộ não xử lý hiện tại: <b className="text-brand">{aiProvider.toUpperCase()}</b> • Nguồn
            quản trị: <b>{adminUrl || 'Mặc định'}</b>
          </p>
          <label className="grid gap-1 text-sm font-medium">
            Địa chỉ máy chủ API (dành cho Mobile App / Capacitor, để trống nếu dùng mặc định)
            <input
              className="field"
              placeholder="Ví dụ: http://192.168.100.173:9090"
              value={serverUrlInput}
              onChange={(e) => setServerUrlInput(e.target.value)}
            />
          </label>
          <div className="flex flex-wrap gap-2">
            <button
              type="button"
              className="btn"
              onClick={() => {
                setApiBaseOverride(serverUrlInput);
                showToast('Đã lưu địa chỉ máy chủ API');
              }}
            >
              Lưu cấu hình API
            </button>
            <a href="/mobile-preview.html" target="_blank" rel="noreferrer" className="ghost">
              📱 Mở khung giả lập Mobile App
            </a>
          </div>
        </div>
      );
    }

    return (
      <form
        className="card grid max-w-xl gap-3"
        onSubmit={(e) => {
          e.preventDefault();
          showToast('Đã lưu cài đặt công ty');
        }}
      >
        <CardHead icon="🏢" title="Thông tin công ty" />
        {(
          [
            ['company', 'Tên công ty'],
            ['email', 'Email'],
            ['phone', 'Điện thoại'],
            ['address', 'Địa chỉ'],
          ] as const
        ).map(([k, label]) => (
          <label key={k} className="grid gap-1 text-sm font-medium">
            {label}
            <input
              required
              className="field"
              value={companySettings[k]}
              onChange={(e) =>
                setCompanySettings((prev) => ({ ...prev, [k]: e.target.value }))
              }
            />
          </label>
        ))}
        <label className="flex items-center gap-2 text-sm">
          <input
            type="checkbox"
            checked={companySettings.notify}
            onChange={(e) =>
              setCompanySettings((prev) => ({ ...prev, notify: e.target.checked }))
            }
          />
          Hiện số thông báo trên chuông
        </label>
        <button type="submit" className="btn justify-self-start">
          Lưu thay đổi
        </button>
      </form>
    );
  };

  return (
    <div>
      {/* Mobile dark overlay */}
      <div
        className={`fixed inset-0 z-30 bg-black/50 lg:hidden ${mobileDrawerOpen ? '' : 'hidden'}`}
        onClick={() => setMobileDrawerOpen(false)}
      />

      {/* LASA - AI CENTER Navy Gradient Sidebar — chỉ hiển thị Module tài khoản được cấp quyền */}
      <aside
        className={`fixed inset-y-0 left-0 z-40 flex w-60 flex-col overflow-y-auto bg-gradient-to-b from-navy via-navy to-[#0a3590] p-3 transition-transform ${mobileDrawerOpen ? '' : '-translate-x-full'
          } ${desktopSidebarOpen ? 'lg:translate-x-0' : ''}`}
      >
        <div className="mb-4 flex items-center gap-3 px-2 pt-3">
          <svg viewBox="0 0 24 24" className="h-10 w-10 shrink-0">
            <path fill="#38bdf8" d="M12 1l10 5.5-10 5.5L2 6.5z" />
            <path fill="#0b5cf5" d="M2 8l9 5v10l-9-5z" />
            <path fill="#7dd3fc" d="M22 8l-9 5v10l9-5z" />
          </svg>
          <div>
            <span className="block text-[14px] font-bold text-white">{companySettings.company}</span>
            <span className="block text-[11px] font-medium" style={{ color: '#93c5fd' }}>
              {DEPARTMENT_META[currentUser.department]?.icon || '🏢'}{' '}
              {currentUser.department || 'Ban giám đốc'}
            </span>
          </div>
        </div>

        <nav className="space-y-1">
          {(() => {
            const nonOverviewMods = allowedModuleKeys.filter((k) => k !== 'overview');
            // Nhân viên chuyên biệt phòng Kinh doanh -> hiển thị thẳng cấp cha-con (Báo giá, Đơn hàng, Hợp đồng, Công nợ)
            const isDedicatedSalesStaff =
              currentUser.role === 'staff' &&
              nonOverviewMods.length === 1 &&
              nonOverviewMods[0] === 'business';

            if (isDedicatedSalesStaff || demoMenu) {
              return (
                <>
                  {!demoMenu && (
                    <button
                      type="button"
                      className={`nav ${mod === 'overview' ? 'active' : ''}`}
                      onClick={() => navigate('overview', 0)}
                    >
                      <span>🏠</span>
                      <span>Tổng quan</span>
                    </button>
                  )}

                  <div className="sidebar-section-divider">Nghiệp vụ Kinh doanh</div>

                  {BUSINESS_SKILL_TREE.map((group) => {
                    const isOpen = !!expandedSkillGroups[group.id];
                    const hasActiveChild =
                      mod === 'business' &&
                      tab === 1 &&
                      group.items.some((sk) => sk.id === businessSkillId);
                    return (
                      <div key={group.id}>
                        <button
                          type="button"
                          className={`sidebar-parent-btn ${hasActiveChild ? 'has-active' : ''}`}
                          onClick={() =>
                            setExpandedSkillGroups((prev) => ({
                              ...prev,
                              [group.id]: !prev[group.id],
                            }))
                          }
                        >
                          <span>{group.icon}</span>
                          <span className="flex-1 truncate">{group.label}</span>
                          <span className="sidebar-caret">{isOpen ? '▾' : '▸'}</span>
                        </button>
                        {isOpen && (
                          <div className="sidebar-sublist">
                            {group.items.map((sk) => {
                              const isActiveSkill =
                                mod === 'business' && tab === 1 && businessSkillId === sk.id;
                              return (
                                <button
                                  key={sk.id}
                                  type="button"
                                  className={`sidebar-subitem ${isActiveSkill ? 'active' : ''}`}
                                  onClick={() => {
                                    setBusinessSkillId(sk.id);
                                    navigate('business', 1);
                                  }}
                                >
                                  <span className="sidebar-subdot" />
                                  <span className="truncate">{sk.label}</span>
                                </button>
                              );
                            })}
                          </div>
                        )}
                      </div>
                    );
                  })}
                </>
              );
            }

            // Role Quản lý / Ban giám đốc (nhiều phòng ban): cấp 1 là phòng ban -> mở Kinh doanh -> cấp 2 (Báo giá/Đơn hàng...) -> cấp 3 (kỹ năng)
            const bizOpen = managerBizExpanded || mod === 'business';
            return allowedModuleKeys.map((key) => {
              const item = MODULE_META[key];
              const isBiz = key === 'business';
              if (!isBiz) {
                return (
                  <button
                    key={key}
                    type="button"
                    className={`nav ${mod === key ? 'active' : ''}`}
                    onClick={() => navigate(key, 0)}
                  >
                    <span>{item.icon}</span>
                    <span>{item.name}</span>
                  </button>
                );
              }
              return (
                <div key={key}>
                  <button
                    type="button"
                    className={`nav ${mod === 'business' && tab === 0 ? 'active' : ''}`}
                    onClick={() => {
                      if (mod === 'business' && tab === 0) {
                        setManagerBizExpanded((v) => !v);
                      } else {
                        setManagerBizExpanded(true);
                        navigate('business', 0);
                      }
                    }}
                  >
                    <span>{item.icon}</span>
                    <span className="flex-1 text-left">{item.name}</span>
                    <span className="sidebar-caret">{bizOpen ? '▾' : '▸'}</span>
                  </button>

                  {bizOpen && (
                    <div className="sidebar-nested-wrap">
                      {BUSINESS_SKILL_TREE.map((group) => {
                        const isOpen = !!expandedSkillGroups[`mgr_${group.id}`];
                        return (
                          <div key={group.id}>
                            <button
                              type="button"
                              className="sidebar-nested-parent"
                              onClick={() =>
                                setExpandedSkillGroups((prev) => ({
                                  ...prev,
                                  [`mgr_${group.id}`]: !prev[`mgr_${group.id}`],
                                }))
                              }
                            >
                              <span>{group.icon}</span>
                              <span className="flex-1 truncate">{group.label}</span>
                              <span className="sidebar-caret">{isOpen ? '▾' : '▸'}</span>
                            </button>
                            {isOpen && (
                              <div className="sidebar-nested-sublist">
                                {group.items.map((sk) => {
                                  const isActiveSkill =
                                    mod === 'business' && tab === 1 && businessSkillId === sk.id;
                                  return (
                                    <button
                                      key={sk.id}
                                      type="button"
                                      className={`sidebar-subitem ${isActiveSkill ? 'active' : ''}`}
                                      onClick={() => {
                                        setBusinessSkillId(sk.id);
                                        navigate('business', 1);
                                      }}
                                    >
                                      <span className="sidebar-subdot" />
                                      <span className="truncate">{sk.label}</span>
                                    </button>
                                  );
                                })}
                              </div>
                            )}
                          </div>
                        );
                      })}
                    </div>
                  )}
                </div>
              );
            });
          })()}
        </nav>

        <div className="mt-auto pt-4">
          <button
            type="button"
            className="nav"
            onClick={handleLogout}
            style={{ color: '#fecaca' }}
          >
            <span>🚪</span>
            <span>Đăng xuất</span>
          </button>
        </div>
      </aside>

      {/* Main Content Shell */}
      <div className={desktopSidebarOpen ? 'lg:pl-60' : ''}>
        {/* Sticky Top Header */}
        <header className="sticky top-0 z-20 flex items-center gap-2 border-b border-slate-200 bg-white px-3 py-2.5 sm:gap-4 sm:px-6">
          <button
            type="button"
            onClick={toggleMenu}
            className="p-1 text-2xl"
            aria-label="Đóng mở menu"
          >
            ☰
          </button>

          {allowedModuleKeys.includes('business') && (
            <button
              type="button"
              onClick={() => navigate('business', 1)}
              className={`ghost !py-1 text-xs font-semibold ${mod === 'business' && tab === 1 ? 'text-brand' : 'text-slate-600'
                }`}
            >
              🤖 Báo giá AI
            </button>
          )}

          <button
            type="button"
            onClick={() => {
              if (allowedModuleKeys.includes('hr')) {
                navigate('hr', 2);
              } else {
                setMyLeaveOpen(true);
              }
            }}
            className={`ghost !py-1 text-xs font-semibold ${mod === 'hr' && tab === 2 ? 'text-brand' : 'text-slate-600'
              }`}
          >
            📅 Xin nghỉ phép
          </button>

          <button
            type="button"
            onClick={() => setCrmModalOpen(true)}
            className={`ghost !py-1 text-xs font-semibold ${crmStatus?.connected ? 'text-green-700' : 'text-amber-700'
              }`}
          >
            {crmStatus?.connected ? '🟢 AMIS CRM' : '🔗 Kết nối CRM'}
          </button>

          <div className="ml-auto hidden items-center gap-1 md:flex">
            <input
              type="date"
              value={dateFrom}
              onChange={(e) => setDateFrom(e.target.value)}
              className="field"
              aria-label="Từ ngày"
            />
            <span>–</span>
            <input
              type="date"
              value={dateTo}
              onChange={(e) => setDateTo(e.target.value)}
              className="field"
              aria-label="Đến ngày"
            />
          </div>

          <div ref={bellRef} className="relative ml-auto md:ml-0">
            <button
              type="button"
              onClick={() => setNoticesOpen((v) => !v)}
              className="relative p-2 text-xl"
              aria-label="Thông báo"
            >
              🔔
              {companySettings.notify && notices.length > 0 && (
                <span className="absolute right-0 top-0 rounded-full bg-red-600 px-1.5 text-[10px] font-bold text-white">
                  {notices.length}
                </span>
              )}
            </button>

            {noticesOpen && (
              <div className="absolute -right-24 z-30 mt-2 w-72 rounded-xl border border-slate-200 bg-white p-3 text-sm shadow-xl sm:right-0">
                {notices.length === 0 ? (
                  <p>Không có thông báo.</p>
                ) : (
                  notices.map((n, i) => (
                    <button
                      key={i}
                      type="button"
                      className="block w-full rounded-lg p-2 text-left hover:bg-slate-100"
                      onClick={() => navigate(n.mod, n.tab)}
                    >
                      {n.text}
                    </button>
                  ))
                )}
              </div>
            )}
          </div>

          {/* Account Profile Menu */}
          <div ref={accountRef} className="relative border-l border-slate-200 pl-3">
            <button
              type="button"
              onClick={() => setAccountMenuOpen((v) => !v)}
              className="flex items-center gap-3 rounded-xl px-1.5 py-1 text-left hover:bg-slate-50"
            >
              <div className="grid h-10 w-10 place-items-center rounded-full bg-brand text-sm font-bold text-white">
                {getInitials(currentUser.full_name)}
              </div>
              <div className="hidden text-sm sm:block">
                <p className="font-semibold">{currentUser.full_name}</p>
                <p className="text-xs text-slate-500">
                  {currentUser.title || `@${currentUser.username}`} ▾
                </p>
              </div>
            </button>

            {accountMenuOpen && (
              <div className="account-menu-dropdown">
                <div className="account-menu-head">
                  <p className="text-sm font-bold">{currentUser.full_name}</p>
                  <p className="text-xs text-slate-500">
                    @{currentUser.username} • {currentUser.email}
                  </p>
                  <p className="mt-1 text-[11px] font-semibold text-brand">
                    Quyền truy cập: {allowedModuleKeys.length}/{ALL_MODULE_KEYS.length} module
                  </p>
                </div>

                <button
                  type="button"
                  className="account-menu-btn"
                  onClick={() => {
                    setAccountMenuOpen(false);
                    setCrmModalOpen(true);
                  }}
                >
                  <span>{crmStatus?.connected ? '🟢' : '🔗'}</span>
                  <span>
                    {crmStatus?.connected ? 'AMIS CRM (Đã kết nối)' : 'Kết nối AMIS CRM cá nhân'}
                  </span>
                </button>

                <button
                  type="button"
                  className="account-menu-btn"
                  onClick={() => {
                    setAccountMenuOpen(false);
                    setMyLeaveOpen(true);
                  }}
                >
                  <span>📅</span>
                  <span>Đơn nghỉ phép của tôi</span>
                </button>

                <button
                  type="button"
                  className="account-menu-btn"
                  onClick={() => {
                    setAccountMenuOpen(false);
                    setChangePassOpen(true);
                  }}
                >
                  <span>🔑</span>
                  <span>Đổi mật khẩu</span>
                </button>

                {currentUser.role === 'admin' && allowedModuleKeys.includes('hr') && (
                  <button
                    type="button"
                    className="account-menu-btn"
                    onClick={() => navigate('hr', 1)}
                  >
                    <span>👥</span>
                    <span>Nhân viên &amp; Tài khoản</span>
                  </button>
                )}

                <button
                  type="button"
                  className="account-menu-btn danger"
                  onClick={handleLogout}
                >
                  <span>🚪</span>
                  <span>Đăng xuất</span>
                </button>
              </div>
            )}
          </div>
        </header>

        {/* Hero Banner (ẩn khi đang mở trực tiếp khung chat các skill nghiệp vụ để tối đa không gian làm việc) */}
        {!(mod === 'business' && tab === 1) && (
          <div className="hero-banner relative overflow-hidden border-b border-slate-200 bg-gradient-to-r from-white via-blue-50 to-blue-200 px-4 py-4 sm:px-8">
            <img src={HERO_BANNER_SRC} alt="" className="hero-banner-img" />
            <div className="relative" style={{ zIndex: 1, maxWidth: '42rem' }}>
              <h1 className="text-xl font-bold text-blue-950 sm:text-2xl">{heroTitle}</h1>
              <p className="mt-1 text-sm text-slate-600">{heroSub}</p>
            </div>
          </div>
        )}

        {/* Main Workspace */}
        <main className="space-y-4 p-3 sm:p-4">
          {currentMeta.tabs.length > 1 && mod !== 'business' && (
            <div className="flex gap-1 overflow-x-auto">
              {currentMeta.tabs.map((tName, idx) => (
                <button
                  key={tName}
                  type="button"
                  className={`tab ${idx === tab ? 'active' : ''}`}
                  onClick={() => navigate(mod, idx)}
                >
                  {tName}
                </button>
              ))}
            </div>
          )}

          <div className="space-y-4">{renderView()}</div>
        </main>
      </div>

      {/* Change Password Modal */}
      <ChangePasswordModal
        open={changePassOpen}
        onClose={() => setChangePassOpen(false)}
        onSuccess={(msg) => {
          logActivity('Đổi mật khẩu tài khoản cá nhân', '🔑');
          showToast(msg);
        }}
      />

      {/* Personal Leave Request Modal (cho mọi nhân viên dù không có quyền xem toàn bộ Nhân sự) */}
      <MyLeaveModal
        open={myLeaveOpen}
        onClose={() => setMyLeaveOpen(false)}
        currentUser={currentUser}
        leaves={leaves}
        loading={leavesLoading}
        onLeavesChanged={setLeaves}
        onReload={reloadLeaves}
        onToast={showToast}
        onLogActivity={logActivity}
      />

      {/* Modal Kết nối AMIS CRM chạy ngầm (Headless) theo từng nhân sự */}
      <CrmConnectModal
        open={crmModalOpen}
        onClose={() => setCrmModalOpen(false)}
        currentUser={currentUser}
        crmStatus={crmStatus}
        onStatusChange={setCrmStatus}
        onToast={showToast}
        onLogActivity={logActivity}
      />

      {/* Toast Notification */}
      {toastMsg && (
        <div
          role="status"
          className="fixed bottom-4 right-4 z-50 rounded-lg bg-ink px-4 py-3 text-sm text-white shadow-lg"
        >
          {toastMsg}
        </div>
      )}
    </div>
  );
};

export default App;
