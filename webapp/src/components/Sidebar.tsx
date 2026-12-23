import React from 'react';
import type { ChatSession, ModuleInfo } from '../types/api';
import { getApiBase, getApiToken, setApiBaseOverride, setApiToken } from '../services/api';

interface SidebarProps {
  collapsed: boolean;
  onToggle: () => void;
  modules: ModuleInfo[];
  activeModuleId: string;
  onSelectModule: (id: string) => void;
  sessions: ChatSession[];
  activeSessionId: string | null;
  onNewSession: () => void;
  onSelectSession: (id: string) => void;
  onDeleteSession: (e: React.MouseEvent, id: string) => void;
  adminUrl: string;
}

export const Sidebar: React.FC<SidebarProps> = ({
  collapsed,
  onToggle,
  modules,
  activeModuleId,
  onSelectModule,
  sessions,
  activeSessionId,
  onNewSession,
  onSelectSession,
  onDeleteSession,
  adminUrl,
}) => {
  const handleConfigServer = () => {
    const current = getApiBase() || window.location.origin;
    const next = window.prompt(
      'Địa chỉ máy chủ LASAAI Backend (dùng cho Mobile App, để trống để dùng mặc định):',
      current,
    );
    if (next === null) return;
    const token = window.prompt(
      'Mã truy cập (API_TOKEN, hiện khi chạy: python3 start.py --lan). Để trống nếu dùng trên chính máy chủ:',
      getApiToken(),
    );
    if (token === null) return;
    setApiBaseOverride(next === window.location.origin ? '' : next);
    setApiToken(token);
    window.location.reload();
  };

  return (
    <>
      {!collapsed && <div className="mobile-backdrop" onClick={onToggle} />}
      <aside className={`sidebar ${collapsed ? 'collapsed' : ''}`}>
        <div className="brand-row">
          <div className="brand-identity">
            <div className="brand-mark">LA</div>
            <span className="brand-name">LASAAI</span>
            <span className="brand-tag">APP</span>
          </div>
          <button className="icon-btn" onClick={onToggle} title="Thu gọn thanh bên">
            <svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
              <rect x="3" y="3" width="18" height="18" rx="3" />
              <line x1="9" y1="3" x2="9" y2="21" />
            </svg>
          </button>
        </div>

        <div className="sidebar-label">Phân hệ nghiệp vụ</div>
        <div className="module-list">
          {modules.map((mod) => (
            <div
              key={mod.id}
              className={`module-item ${activeModuleId === mod.id ? 'active' : ''}`}
              onClick={() => onSelectModule(mod.id)}
            >
              <div className="module-left">
                <span>{mod.icon}</span>
                <span>{mod.name}</span>
              </div>
              <span className="module-badge">{mod.badge}</span>
            </div>
          ))}
        </div>

        <button className="new-session-btn" onClick={onNewSession}>
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round">
            <line x1="12" y1="5" x2="12" y2="19" />
            <line x1="5" y1="12" x2="19" y2="12" />
          </svg>
          <span>Tạo phiên báo giá mới</span>
        </button>

        <div className="sidebar-label">Lịch sử báo giá</div>
        <div className="history-list">
          {sessions.length === 0 ? (
            <div className="empty-history">Chưa có phiên báo giá nào</div>
          ) : (
            sessions.map((s) => (
              <div
                key={s.id}
                className={`history-item ${s.id === activeSessionId ? 'active' : ''}`}
                onClick={() => onSelectSession(s.id)}
              >
                <span className="history-title">{s.title}</span>
                <button
                  className="history-del"
                  onClick={(e) => onDeleteSession(e, s.id)}
                  title="Xóa"
                >
                  ×
                </button>
              </div>
            ))
          )}
        </div>

        <div className="sidebar-footer">
          <div className="avatar-circle">KD</div>
          <div style={{ minWidth: 0, flex: 1 }}>
            <div className="footer-team">Phòng Kinh Doanh</div>
            <div className="footer-sub">{adminUrl || 'LASAAI Workspace'}</div>
          </div>
          <button
            className="icon-btn"
            onClick={handleConfigServer}
            title="Cấu hình địa chỉ máy chủ cho App"
          >
            ⚙️
          </button>
        </div>
      </aside>
    </>
  );
};
