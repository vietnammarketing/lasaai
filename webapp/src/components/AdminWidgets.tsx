import React, { useState } from 'react';
import {
  ActivityEntry,
  COLORS,
  ColorKey,
  DealItem,
  MONTHS,
  SALES_PERF,
  STAGES,
  TableCol,
  TableDef,
  TableId,
  dec,
  exportCsv,
  pct,
  statusTone,
  vnd,
} from '../data/centerLasaData';
import type { UserAccount } from '../types/api';

/* ================= CARD HEADER ================= */
export const CardHead: React.FC<{
  icon: string;
  title: string;
  right?: React.ReactNode;
}> = ({ icon, title, right }) => (
  <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
    <h2 className="font-bold">
      {icon} {title}
    </h2>
    {right}
  </div>
);

/* ================= KPI CARDS ================= */
export interface KpiItem {
  label: string;
  value: string | number;
  icon: string;
  color: ColorKey;
  change?: number;
  badIfUp?: boolean;
}

export const KpiGrid: React.FC<{ list: KpiItem[] }> = ({ list }) => {
  const cols =
    list.length === 5 ? 'lg:grid-cols-3 min-[1400px]:grid-cols-5' : 'xl:grid-cols-4';
  return (
    <div className={`grid gap-3 sm:grid-cols-2 ${cols}`}>
      {list.map((item, idx) => {
        const c = COLORS[item.color];
        const hasChange = typeof item.change === 'number';
        const good = hasChange
          ? item.badIfUp
            ? item.change! < 0
            : item.change! > 0
          : true;
        return (
          <div
            key={idx}
            className="card"
            style={{ background: `linear-gradient(135deg,#fff 55%,${c}14)` }}
          >
            <div className="flex items-center gap-3">
              <span
                className="grid h-11 w-11 place-items-center rounded-xl text-xl"
                style={{ background: `${c}22` }}
              >
                {item.icon}
              </span>
              <span className="text-sm font-semibold">{item.label}</span>
            </div>
            <p className="mt-2 text-xl font-bold 2xl:text-2xl">{item.value}</p>
            {hasChange && (
              <div className="mt-1 flex items-end justify-between gap-2">
                <p className="text-[11px]">
                  <b className={good ? 'text-green-600' : 'text-red-500'}>
                    {item.change! > 0 ? '▲ +' : '▼ −'}
                    {dec(Math.abs(item.change!))}%
                  </b>{' '}
                  so với tháng trước
                </p>
                <svg viewBox="0 0 60 24" className="h-6 w-14 shrink-0">
                  <path
                    d="M1 21C10 20 12 10 21 13S32 18 40 11 52 3 59 4"
                    fill="none"
                    stroke={c}
                    strokeWidth="2"
                  />
                </svg>
              </div>
            )}
          </div>
        );
      })}
    </div>
  );
};

/* ================= PURE SVG CHART CARD ================= */
export interface ChartSeries {
  name: string;
  values: number[];
  color: string;
}

export const SvgChartCard: React.FC<{
  icon: string;
  title: string;
  type: 'line' | 'bar';
  series: ChartSeries[];
  unit?: string;
  dp?: number;
  range: number;
  onRangeChange: (r: number) => void;
}> = ({ icon, title, type, series, unit = '', dp = 1, range, onRangeChange }) => {
  const W = 600;
  const H = 230;
  const L = 44;
  const B = 24;
  const TOP = 22;

  const labels = MONTHS.slice(-range);
  const data = series.map((s) => ({
    ...s,
    vals: s.values.slice(-range),
  }));
  const all = data.flatMap((d) => d.vals);
  const min = type === 'line' ? Math.min(...all) * 0.85 : 0;
  const max = Math.max(...all) * 1.08 || 1;
  const step = (W - L) / labels.length;
  const x = (i: number) => L + step * (i + 0.5);
  const y = (v: number) => TOP + (H - TOP - B) * (1 - (v - min) / (max - min || 1));
  const f = (v: number) =>
    v.toLocaleString('vi-VN', { minimumFractionDigits: dp, maximumFractionDigits: dp });

  const gridTicks = [0, 1, 2, 3, 4].map((i) => min + ((max - min) * i) / 4);

  return (
    <div className="card">
      <CardHead
        icon={icon}
        title={title}
        right={
          <select
            className="field !py-1"
            value={range}
            onChange={(e) => onRangeChange(Number(e.target.value))}
            aria-label="Khoảng thời gian"
          >
            <option value={6}>6 tháng gần nhất</option>
            <option value={3}>3 tháng gần nhất</option>
          </select>
        }
      />
      <p className="text-xs text-slate-500">{unit}</p>
      <div className="overflow-x-auto">
        <svg
          viewBox={`0 0 ${W} ${H}`}
          className="max-h-80 w-full min-w-[460px] fill-slate-600 text-[11px]"
        >
          {gridTicks.map((v, idx) => (
            <React.Fragment key={idx}>
              <line x1={L} x2={W} y1={y(v)} y2={y(v)} stroke="#e2e8f0" />
              <text x={L - 6} y={y(v) + 4} textAnchor="end">
                {f(v)}
              </text>
            </React.Fragment>
          ))}
          {labels.map((m, i) => (
            <text key={m} x={x(i)} y={H - 6} textAnchor="middle">
              {m}
            </text>
          ))}

          {data.map((s, sIdx) => {
            if (type === 'bar') {
              const bw = Math.min(30, (step * 0.8) / data.length);
              return (
                <React.Fragment key={s.name}>
                  {s.vals.map((v, i) => {
                    const bx = x(i) - (bw * data.length) / 2 + bw * sIdx;
                    return (
                      <React.Fragment key={i}>
                        <rect
                          x={bx + 1}
                          y={y(v)}
                          width={bw - 2}
                          height={Math.max(0, y(min) - y(v))}
                          rx="2"
                          fill={s.color}
                        >
                          <title>
                            {s.name}: {f(v)}
                          </title>
                        </rect>
                        <text
                          x={bx + bw / 2}
                          y={y(v) - 5}
                          textAnchor="middle"
                          fontWeight="700"
                        >
                          {f(v)}
                        </text>
                      </React.Fragment>
                    );
                  })}
                </React.Fragment>
              );
            }

            const pts = s.vals.map((v, i) => `${x(i)},${y(v)}`).join(' ');
            return (
              <React.Fragment key={s.name}>
                {sIdx === 0 && (
                  <polygon
                    points={`${x(0)},${y(min)} ${pts} ${x(s.vals.length - 1)},${y(min)}`}
                    fill={s.color}
                    opacity=".1"
                  />
                )}
                <polyline
                  points={pts}
                  fill="none"
                  stroke={s.color}
                  strokeWidth="2.5"
                  strokeDasharray={sIdx ? '7 5' : undefined}
                />
                {s.vals.map((v, i) => (
                  <React.Fragment key={i}>
                    <circle
                      cx={x(i)}
                      cy={y(v)}
                      r="4"
                      fill="#fff"
                      stroke={s.color}
                      strokeWidth="2"
                    >
                      <title>
                        {s.name}: {f(v)}
                      </title>
                    </circle>
                    <text
                      x={x(i)}
                      y={y(v) + (sIdx ? 18 : -10)}
                      textAnchor="middle"
                      fontWeight="700"
                      style={{ fill: s.color }}
                    >
                      {f(v)}
                    </text>
                  </React.Fragment>
                ))}
              </React.Fragment>
            );
          })}
        </svg>
      </div>
      <div className="flex justify-center gap-5 text-xs">
        {data.map((d) => (
          <span key={d.name}>
            <i
              className="mr-1 inline-block h-3 w-3 rounded-sm"
              style={{ background: d.color }}
            />
            {d.name}
          </span>
        ))}
      </div>
    </div>
  );
};

/* ================= PROGRESS BARS CARD ================= */
export const ProgressBarsCard: React.FC<{
  icon: string;
  title: string;
  items: [string, number, string | number][];
}> = ({ icon, title, items }) => {
  const max = Math.max(1, ...items.map((i) => i[1]));
  return (
    <div className="card">
      <CardHead icon={icon} title={title} />
      <div className="space-y-3 text-sm">
        {items.map(([label, val, text], idx) => (
          <div key={idx}>
            <div className="mb-1 flex justify-between gap-2">
              <span>{label}</span>
              <b>{text}</b>
            </div>
            <div className="h-2 rounded-full bg-slate-100">
              <div
                className="h-2 rounded-full bg-brand"
                style={{ width: `${(val / max) * 100}%` }}
              />
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

/* ================= SALES PERFORMANCE TABLE ================= */
export function buildRealSalesPerf(
  users: UserAccount[],
): { user: UserAccount; salesM: number; targetM: number; conv: number }[] {
  const realSales = users.filter(
    (u) => u.department === 'Kinh doanh' && u.employment_status !== 'Nghỉ việc',
  );
  return realSales.map((u) => {
    const matched = SALES_PERF.find(
      ([name]) => name.trim().toLowerCase() === u.full_name.trim().toLowerCase(),
    );
    return {
      user: u,
      salesM: matched ? matched[1] : 0,
      targetM: matched ? matched[2] : 1500,
      conv: matched ? matched[3] : 0,
    };
  });
}

export const SalesPerformanceCard: React.FC<{
  currentUser: UserAccount;
  users: UserAccount[];
}> = ({ currentUser, users }) => {
  const canViewTeam = currentUser.role === 'admin' || currentUser.role === 'manager';
  const sourceUsers = canViewTeam
    ? users
    : currentUser.department === 'Kinh doanh'
    ? [currentUser]
    : [];
  const rows = buildRealSalesPerf(sourceUsers);

  return (
    <div className="card">
      <CardHead
        icon="🎯"
        title={canViewTeam ? 'Hiệu suất nhân viên kinh doanh' : 'Hiệu suất kinh doanh của tôi'}
        right={
          <span className="rounded-full bg-slate-100 px-2.5 py-0.5 text-xs font-medium text-slate-600">
            {canViewTeam
              ? `Nhân sự phòng Kinh doanh (${rows.length})`
              : 'Chỉ xem dữ liệu cá nhân'}
          </span>
        }
      />
      <div className="overflow-x-auto">
        <table className="w-full text-[13px]">
          <thead>
            <tr>
              <th className="th">Nhân viên</th>
              <th className="th">Doanh số</th>
              <th className="th">Chỉ tiêu</th>
              <th className="th">Đạt chỉ tiêu</th>
              <th className="th">Tỷ lệ chuyển đổi</th>
            </tr>
          </thead>
          <tbody>
            {rows.length === 0 ? (
              <tr>
                <td className="td text-center text-slate-500" colSpan={5}>
                  Chưa có nhân viên nào thuộc phòng Kinh doanh đang làm việc
                </td>
              </tr>
            ) : (
              rows.map(({ user, salesM, targetM, conv }) => (
                <tr key={user.id}>
                  <td className="td">
                    <div className="font-semibold">👤 {user.full_name}</div>
                    <div className="text-xs text-slate-500">
                      @{user.username}
                      {user.title ? ` • ${user.title}` : ''}
                    </div>
                  </td>
                  <td className="td">{vnd(salesM * 1e6)}</td>
                  <td className="td">{vnd(targetM * 1e6)}</td>
                  <td className="td font-bold text-green-600">{pct(salesM, targetM)}</td>
                  <td className="td">
                    <div className="flex items-center gap-2">
                      <div className="h-2 w-12 rounded-full bg-slate-200 2xl:w-24">
                        <div
                          className="h-2 rounded-full bg-green-600"
                          style={{ width: `${Math.min(100, (conv / 32) * 100)}%` }}
                        />
                      </div>
                      <b>{dec(conv)}%</b>
                    </div>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
};

/* ================= RECENT ACTIVITY TABLE ================= */
export const ActivityLogCard: React.FC<{
  activities: ActivityEntry[];
  limit?: number;
  onViewAll?: () => void;
}> = ({ activities, limit, onViewAll }) => {
  const list = limit ? activities.slice(0, limit) : activities;
  return (
    <div className="card">
      <CardHead
        icon="🕘"
        title="Hoạt động gần đây"
        right={
          limit && onViewAll ? (
            <button className="text-sm font-semibold text-brand" onClick={onViewAll}>
              Xem tất cả →
            </button>
          ) : null
        }
      />
      <div className="overflow-x-auto">
        <table className="w-full text-[13px]">
          <thead>
            <tr>
              <th className="th">Thời gian</th>
              <th className="th">Hoạt động</th>
              <th className="th">Người thực hiện</th>
            </tr>
          </thead>
          <tbody>
            {list.map((a, idx) => (
              <tr key={idx}>
                <td className="td">{a.time}</td>
                <td className="td !whitespace-normal">
                  {a.icon} {a.text}
                </td>
                <td className="td">{a.actor}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};

/* ================= REUSABLE CRUD TABLE & MODAL ================= */
function renderCell(row: Record<string, any>, col: TableCol) {
  const v = row[col.key];
  if (col.type === 'money') return vnd(v);
  if (col.type === 'number') return Number(v || 0).toLocaleString('vi-VN');
  if (col.type === 'date') return String(v || '').split('-').reverse().join('/');
  if (col.type === 'status') {
    return (
      <span className={`rounded-full px-2.5 py-0.5 text-xs font-medium ${statusTone(String(v))}`}>
        {String(v)}
      </span>
    );
  }
  return String(v ?? '');
}

export const CrudTableCard: React.FC<{
  tableId: TableId;
  table: TableDef;
  onSaveRow: (tableId: TableId, row: Record<string, any>, editIndex?: number) => void;
  onDeleteRow: (tableId: TableId, index: number) => void;
  extraRight?: React.ReactNode;
}> = ({ tableId, table, onSaveRow, onDeleteRow, extraRight }) => {
  const [query, setQuery] = useState('');
  const [confirmDelIdx, setConfirmDelIdx] = useState<number | null>(null);
  const [modalOpen, setModalOpen] = useState(false);
  const [editingIndex, setEditingIndex] = useState<number | undefined>(undefined);
  const [formState, setFormState] = useState<Record<string, any>>({});

  const matched = table.rows
    .map((r, i) => ({ r, i }))
    .filter(({ r }) =>
      Object.values(r).join(' ').toLowerCase().includes(query.toLowerCase()),
    );

  const openModal = (idx?: number) => {
    setEditingIndex(idx);
    if (idx === undefined) {
      const defaults: Record<string, any> = {};
      table.cols.forEach((c) => {
        defaults[c.key] = c.options ? c.options[0] : '';
      });
      setFormState(defaults);
    } else {
      setFormState({ ...table.rows[idx] });
    }
    setModalOpen(true);
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const cleaned = { ...formState };
    table.cols.forEach((c) => {
      if (c.type === 'money' || c.type === 'number') {
        cleaned[c.key] = Number(cleaned[c.key] || 0);
      }
    });
    onSaveRow(tableId, cleaned, editingIndex);
    setModalOpen(false);
  };

  return (
    <div className="card">
      <CardHead
        icon="📋"
        title={table.title}
        right={
          <div className="flex flex-wrap gap-2">
            {extraRight}
            <input
              className="field"
              type="search"
              placeholder="Tìm kiếm..."
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              aria-label="Tìm kiếm"
            />
            <button
              type="button"
              className="ghost"
              onClick={() =>
                exportCsv(
                  tableId,
                  table.cols.map((c) => c.label),
                  table.rows.map((r) => table.cols.map((c) => r[c.key])),
                )
              }
            >
              ⬇ Xuất CSV
            </button>
            <button type="button" className="btn" onClick={() => openModal(undefined)}>
              + Thêm mới
            </button>
          </div>
        }
      />

      <div className="overflow-x-auto">
        <table className="w-full text-[13px]">
          <thead>
            <tr>
              {table.cols.map((c) => (
                <th key={c.key} className="th">
                  {c.label}
                </th>
              ))}
              <th className="th" />
            </tr>
          </thead>
          <tbody>
            {matched.length === 0 ? (
              <tr>
                <td className="td text-center text-slate-500" colSpan={table.cols.length + 1}>
                  Không có dữ liệu
                </td>
              </tr>
            ) : (
              matched.map(({ r, i }) => (
                <tr key={i} className="hover:bg-slate-50">
                  {table.cols.map((c) => (
                    <td key={c.key} className="td">
                      {renderCell(r, c)}
                    </td>
                  ))}
                  <td className="td text-right">
                    <button
                      type="button"
                      className="px-2 text-brand"
                      onClick={() => openModal(i)}
                    >
                      Sửa
                    </button>
                    <button
                      type="button"
                      className="px-2 text-red-500"
                      onClick={() => {
                        if (confirmDelIdx === i) {
                          setConfirmDelIdx(null);
                          onDeleteRow(tableId, i);
                        } else {
                          setConfirmDelIdx(i);
                          setTimeout(() => {
                            setConfirmDelIdx((cur) => (cur === i ? null : cur));
                          }, 3000);
                        }
                      }}
                    >
                      {confirmDelIdx === i ? 'Xác nhận xóa?' : 'Xóa'}
                    </button>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>

      {modalOpen && (
        <div
          className="fixed inset-0 z-50 grid place-items-center bg-black/50 p-4"
          onClick={() => setModalOpen(false)}
        >
          <div
            className="w-[92vw] max-w-md rounded-2xl bg-white p-6 text-ink shadow-xl"
            onClick={(e) => e.stopPropagation()}
          >
            <form className="grid gap-3" onSubmit={handleSubmit}>
              <h2 className="text-lg font-bold">
                {editingIndex === undefined ? 'Thêm' : 'Sửa'}: {table.title}
              </h2>
              {table.cols.map((c) => (
                <label key={c.key} className="grid gap-1 text-sm font-medium">
                  {c.label}
                  {c.options ? (
                    <select
                      className="field"
                      value={formState[c.key] ?? c.options[0]}
                      onChange={(e) =>
                        setFormState((prev) => ({ ...prev, [c.key]: e.target.value }))
                      }
                    >
                      {c.options.map((o) => (
                        <option key={o} value={o}>
                          {o}
                        </option>
                      ))}
                    </select>
                  ) : (
                    <input
                      required
                      className="field"
                      type={
                        c.type === 'money' || c.type === 'number'
                          ? 'number'
                          : c.type === 'date'
                          ? 'date'
                          : 'text'
                      }
                      min={c.type === 'money' || c.type === 'number' ? 0 : undefined}
                      value={formState[c.key] ?? ''}
                      onChange={(e) =>
                        setFormState((prev) => ({ ...prev, [c.key]: e.target.value }))
                      }
                    />
                  )}
                </label>
              ))}
              <div className="mt-1 flex justify-end gap-2">
                <button type="button" className="ghost" onClick={() => setModalOpen(false)}>
                  Hủy
                </button>
                <button type="submit" className="btn">
                  Lưu
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};

/* ================= KANBAN PIPELINE ================= */
export const KanbanPipeline: React.FC<{
  deals: DealItem[];
  onMoveDeal: (dealIndex: number, newStage: number) => void;
}> = ({ deals, onMoveDeal }) => {
  return (
    <div className="grid gap-3 md:grid-cols-2 xl:grid-cols-4">
      {STAGES.map((stageName, stageIdx) => {
        const list = deals
          .map((d, idx) => ({ d, idx }))
          .filter(({ d }) => d.stage === stageIdx);
        return (
          <div
            key={stageName}
            className="min-h-[180px] rounded-xl bg-slate-200/60 p-3"
            onDragOver={(e) => e.preventDefault()}
            onDrop={(e) => {
              e.preventDefault();
              const rawId = e.dataTransfer.getData('text/plain');
              if (rawId !== '') onMoveDeal(Number(rawId), stageIdx);
            }}
          >
            <h2 className="mb-3 flex justify-between text-sm font-bold">
              <span>{stageName}</span>
              <span>{list.length}</span>
            </h2>
            <div className="space-y-3">
              {list.map(({ d, idx }) => (
                <article
                  key={idx}
                  draggable
                  onDragStart={(e) => e.dataTransfer.setData('text/plain', String(idx))}
                  className="cursor-grab rounded-lg bg-white p-3 text-sm shadow-sm"
                >
                  <p className="font-semibold">{d.title}</p>
                  <p className="text-slate-500">{d.company}</p>
                  <p className="my-2 font-bold text-brand">{vnd(d.value)}</p>
                  <select
                    className="field w-full"
                    value={stageIdx}
                    onChange={(e) => onMoveDeal(idx, Number(e.target.value))}
                    aria-label="Giai đoạn"
                  >
                    {STAGES.map((s, j) => (
                      <option key={s} value={j}>
                        {s}
                      </option>
                    ))}
                  </select>
                </article>
              ))}
            </div>
          </div>
        );
      })}
    </div>
  );
};
