import React, { useState, useEffect } from 'react';
import {
  Building2,
  ChevronDown,
  LogOut,
  User,
  Search,
  UploadCloud,
  Sun,
  Moon,
  Menu,
} from 'lucide-react';
import { useAuth } from '../../context/AuthContext';
import { useTheme } from '../../context/ThemeContext';
import { api } from '../../api/client';
import { Badge } from '../../design-system/Badge';
import { Button } from '../../design-system/Button';
import { NavigationTab } from './Sidebar';

export interface HeaderProps {
  activeTab?: NavigationTab;
  onOpenUpload?: () => void;
  onGlobalSearch?: () => void;
  onOpenMobileMenu?: () => void;
}

export const Header: React.FC<HeaderProps> = ({
  activeTab = 'dashboard',
  onOpenUpload,
  onGlobalSearch,
  onOpenMobileMenu,
}) => {
  const { user, activeTenantId, role, logout } = useAuth();
  const { theme, toggleTheme } = useTheme();
  const [isReady, setIsReady] = useState<boolean | null>(null);
  const [isUserMenuOpen, setIsUserMenuOpen] = useState<boolean>(false);

  useEffect(() => {
    const checkReadiness = async () => {
      try {
        const resp = await api.getReadiness();
        setIsReady(resp.status === 'ready');
      } catch {
        setIsReady(false);
      }
    };
    checkReadiness();
    const interval = setInterval(checkReadiness, 30000);
    return () => clearInterval(interval);
  }, []);

  const tabTitles: Record<NavigationTab, { group: string; title: string }> = {
    dashboard: { group: 'Workspace', title: 'Overview' },
    ask: { group: 'Workspace', title: 'Ask FINARQ' },
    documents: { group: 'Workspace', title: 'Documents' },
    research_studio: { group: 'Workspace', title: 'Research Studio' },
    companies: { group: 'Workspace', title: 'Companies' },
    analysis: { group: 'Workspace', title: 'Financial Analytics' },
    comparisons: { group: 'Workspace', title: 'Comparisons' },
    research: { group: 'Workspace', title: 'Saved Research' },
    collections: { group: 'Workspace', title: 'Collections' },
    truth_graph: { group: 'Intelligence', title: 'Financial Truth Graph' },
    datasources: { group: 'Intelligence', title: 'MCP Connectors' },
    edgar: { group: 'Intelligence', title: 'SEC EDGAR' },
    evaluation: { group: 'Operations', title: 'Evaluation Lab' },
    llmops: { group: 'Operations', title: 'LLMOps' },
    jobs: { group: 'Operations', title: 'Ingestion Jobs' },
    admin: { group: 'Operations', title: 'Activity & Audit' },
    settings: { group: 'System', title: 'Settings' },
    landing: { group: 'Platform', title: 'Platform Overview' },
  };

  const currentTabInfo = tabTitles[activeTab] || { group: 'Workspace', title: 'Overview' };

  return (
    <header className="h-14 px-4 border-b border-obsidian-border-subtle bg-obsidian-header flex items-center justify-between sticky top-0 z-20 select-none">
      {/* Left: Mobile Trigger + Breadcrumbs + Organization */}
      <div className="flex items-center gap-3 min-w-0">
        {onOpenMobileMenu && (
          <button
            onClick={onOpenMobileMenu}
            className="md:hidden p-1.5 rounded-lg text-obsidian-text-secondary hover:text-obsidian-text hover:bg-obsidian-hover transition-colors"
            aria-label="Open navigation menu"
          >
            <Menu className="w-4 h-4" />
          </button>
        )}

        <div className="flex items-center gap-1.5 text-xs font-medium truncate">
          <span className="text-obsidian-muted font-mono text-[11px] uppercase tracking-wider">
            {currentTabInfo.group}
          </span>
          <span className="text-obsidian-border">/</span>
          <span className="text-obsidian-text font-semibold truncate">{currentTabInfo.title}</span>
        </div>

        <div className="hidden lg:flex items-center gap-1.5 px-2 py-0.5 rounded-md bg-obsidian-surface border border-obsidian-border-subtle text-[11px] text-obsidian-text-secondary">
          <Building2 className="w-3 h-3 text-obsidian-muted shrink-0" />
          <span className="text-obsidian-muted">Tenant:</span>
          <span className="font-semibold text-obsidian-text font-mono truncate max-w-[130px]">
            {activeTenantId ? activeTenantId.substring(0, 12) : 'default'}
          </span>
        </div>
      </div>

      {/* Center: Command Palette Trigger */}
      <div className="flex-1 max-w-md mx-4 hidden md:block">
        <button
          onClick={onGlobalSearch}
          className="w-full flex items-center justify-between px-3 py-1.5 rounded-lg bg-obsidian-surface hover:bg-obsidian-surface-2 border border-obsidian-border-subtle hover:border-obsidian-border text-xs text-obsidian-muted hover:text-obsidian-text-secondary transition-colors group"
        >
          <div className="flex items-center gap-2 min-w-0">
            <Search className="w-3.5 h-3.5 text-obsidian-muted group-hover:text-obsidian-text shrink-0" />
            <span className="truncate text-[11px]">Jump to workspace, documents, or research...</span>
          </div>
          <kbd className="px-1.5 py-0.5 rounded bg-obsidian-surface-2 text-[10px] font-mono text-obsidian-muted border border-obsidian-border-subtle shrink-0">
            Ctrl+K
          </kbd>
        </button>
      </div>

      {/* Right: Upload, Readiness, Theme Toggle, Profile */}
      <div className="flex items-center gap-2">
        {onOpenUpload && (
          <Button
            variant="primary"
            size="xs"
            onClick={onOpenUpload}
            icon={<UploadCloud className="w-3.5 h-3.5" />}
          >
            <span className="hidden sm:inline">Upload Document</span>
          </Button>
        )}

        {/* System Status Pill */}
        <div
          className="hidden sm:flex items-center gap-1.5 px-2.5 py-1 rounded-full text-[10px] font-mono bg-obsidian-surface border border-obsidian-border-subtle text-obsidian-text-secondary"
          title="Backend Readiness (/ready)"
        >
          <span
            className={`w-1.5 h-1.5 rounded-full ${
              isReady === true
                ? 'bg-obsidian-success'
                : isReady === false
                ? 'bg-obsidian-error'
                : 'bg-obsidian-muted'
            }`}
          />
          <span className="font-medium">
            {isReady === true ? 'Operational' : isReady === false ? 'Degraded' : 'Checking'}
          </span>
        </div>

        {/* Theme Toggle */}
        <button
          onClick={toggleTheme}
          className="p-1.5 rounded-lg bg-obsidian-surface hover:bg-obsidian-hover border border-obsidian-border-subtle text-obsidian-text-secondary hover:text-obsidian-text transition-colors"
          title={theme === 'dark' ? 'Switch to Light theme' : 'Switch to Dark theme'}
          aria-label="Toggle theme"
          data-testid="theme-toggle"
        >
          {theme === 'dark' ? <Sun className="w-4 h-4" /> : <Moon className="w-4 h-4" />}
        </button>

        {/* User Profile Menu */}
        <div className="relative">
          <button
            onClick={() => setIsUserMenuOpen(!isUserMenuOpen)}
            className="flex items-center gap-2 px-2 py-1 rounded-lg bg-obsidian-surface hover:bg-obsidian-hover border border-obsidian-border-subtle text-xs text-obsidian-text transition-colors"
            data-testid="user-menu-btn"
          >
            <div className="w-5 h-5 rounded-full bg-obsidian-elevated border border-obsidian-border text-obsidian-text flex items-center justify-center font-semibold text-[10px]">
              {user?.email?.charAt(0).toUpperCase() || <User className="w-3 h-3" />}
            </div>
            <span className="font-medium max-w-[90px] truncate hidden sm:inline">
              {user?.email?.split('@')[0] || 'Analyst'}
            </span>
            <ChevronDown className="w-3 h-3 text-obsidian-muted" />
          </button>

          {isUserMenuOpen && (
            <>
              <div
                className="fixed inset-0 z-30"
                onClick={() => setIsUserMenuOpen(false)}
                aria-hidden="true"
              />
              <div className="absolute right-0 mt-2 w-60 bg-obsidian-surface border border-obsidian-border rounded-xl shadow-panel z-40 py-1 text-xs animate-fade-in divide-y divide-obsidian-border-subtle">
                <div className="px-3.5 py-2.5 flex flex-col gap-1">
                  <span className="font-semibold text-obsidian-text truncate">
                    {user?.email || 'analyst@finarq.io'}
                  </span>
                  <div className="flex items-center gap-1.5">
                    <span className="text-obsidian-muted font-mono text-[10px] truncate">
                      Tenant: {activeTenantId ? activeTenantId.substring(0, 10) : 'default'}
                    </span>
                    {role && (
                      <Badge variant="outline" size="xs">
                        {role}
                      </Badge>
                    )}
                  </div>
                </div>
                <div className="p-1">
                  <button
                    onClick={() => {
                      setIsUserMenuOpen(false);
                      logout();
                    }}
                    className="w-full flex items-center gap-2 px-3 py-1.5 text-obsidian-error hover:bg-obsidian-hover rounded-lg transition-colors text-xs font-medium"
                  >
                    <LogOut className="w-3.5 h-3.5" />
                    <span>Sign Out</span>
                  </button>
                </div>
              </div>
            </>
          )}
        </div>
      </div>
    </header>
  );
};
