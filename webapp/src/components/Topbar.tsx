import React from 'react';
import { isCapacitorNative } from '../services/api';

interface TopbarProps {
  sidebarCollapsed: boolean;
  onToggleSidebar: () => void;
  moduleTitle: string;
  aiProvider: string;
}

export const Topbar: React.FC<TopbarProps> = ({
  sidebarCollapsed,
  onToggleSidebar,
  moduleTitle,
  aiProvider,
}) => {
  const providerLabel = aiProvider === 'codex' ? 'Codex CLI' : 'Regex';

  const showPreviewLink = window.self === window.top && !isCapacitorNative();

  return (
    <header className="topbar">
      <div className="topbar-left">
        <button
          className={`icon-btn sidebar-open-btn ${sidebarCollapsed ? 'visible' : ''}`}
          onClick={onToggleSidebar}
          title="Mở thanh bên"
        >
          <svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
            <rect x="3" y="3" width="18" height="18" rx="3" />
            <line x1="9" y1="3" x2="9" y2="21" />
          </svg>
        </button>

        <div className="breadcrumb">
          <span className="bc-root">LASAAI</span>
          <span className="bc-sep">/</span>
          <span className="bc-module">{moduleTitle}</span>
        </div>
      </div>

      <div className="topbar-right">
        {showPreviewLink && (
          <a
            href="/mobile-preview.html"
            className="status-text"
            style={{
              textDecoration: 'none',
              padding: '4px 10px',
              borderRadius: '999px',
              border: '1px solid #bfdbfe',
              background: '#eff6ff',
              color: '#2563eb',
              fontWeight: 600,
              marginRight: '6px',
            }}
          >
            📱 Giả lập Mobile App
          </a>
        )}
        <span className="status-dot" />
        <span className="status-text">Đã kết nối {providerLabel} • Chạy ngầm 100%</span>
      </div>
    </header>
  );
};
