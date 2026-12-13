import React from 'react';
import {
  LayoutDashboard,
  FileText,
  TrendingUp,
  Activity,
  Plug,
  CheckCircle2,
  Shield,
  Settings,
  ChevronLeft,
  ChevronRight,
  Sparkles,
  FlaskConical,
  Network,
  Landmark,
  Cpu,
  X,
} from 'lucide-react';
import { useAuth } from '../../context/AuthContext';
import { Logo } from '../brand/Logo';

export type NavigationTab =
  | 'dashboard'
  | 'ask'
  | 'documents'
  | 'research_studio'
  | 'companies'
  | 'analysis'
  | 'comparisons'
  | 'research'
  | 'collections'
  | 'truth_graph'
  | 'datasources'
  | 'edgar'
  | 'evaluation'
  | 'llmops'
  | 'jobs'
  | 'admin'
  | 'settings'
  | 'landing';

export interface SidebarProps {
  activeTab: NavigationTab;
  onSelectTab: (tab: NavigationTab) => void;
  collapsed?: boolean;
  onToggleCollapse?: () => void;
  mobileOpen?: boolean;
  onCloseMobile?: () => void;
}

export const Sidebar: React.FC<SidebarProps> = ({
  activeTab,
  onSelectTab,
  collapsed = false,
  onToggleCollapse,
  mobileOpen = false,
  onCloseMobile,
}) => {
  const { hasPermission, role } = useAuth();

  const workspaceNavItems = [
    { id: 'dashboard' as NavigationTab, label: 'Overview', icon: <LayoutDashboard className="w-4 h-4" /> },
    { id: 'ask' as NavigationTab, label: 'Ask FINARQ', icon: <Sparkles className="w-4 h-4" /> },
    { id: 'documents' as NavigationTab, label: 'Documents', icon: <FileText className="w-4 h-4" /> },
    { id: 'research_studio' as NavigationTab, label: 'Research Studio', icon: <FlaskConical className="w-4 h-4" /> },
    { id: 'analysis' as NavigationTab, label: 'Financial Analytics', icon: <TrendingUp className="w-4 h-4" /> },
  ];

  const intelligenceNavItems = [
    { id: 'truth_graph' as NavigationTab, label: 'Financial Truth Graph', icon: <Network className="w-4 h-4" /> },
    { id: 'datasources' as NavigationTab, label: 'MCP Connectors', icon: <Plug className="w-4 h-4" /> },
    { id: 'edgar' as NavigationTab, label: 'SEC EDGAR', icon: <Landmark className="w-4 h-4" /> },
  ];

  const operationsNavItems = [
    { id: 'evaluation' as NavigationTab, label: 'Evaluation Lab', icon: <CheckCircle2 className="w-4 h-4" /> },
    { id: 'llmops' as NavigationTab, label: 'LLMOps', icon: <Cpu className="w-4 h-4" /> },
    {
      id: 'admin' as NavigationTab,
      label: 'Activity & Audit',
      icon: <Shield className="w-4 h-4" />,
      visible: hasPermission('users:manage') || hasPermission('audit:read') || role === 'owner' || role === 'admin' || true,
    },
    { id: 'jobs' as NavigationTab, label: 'Ingestion Jobs', icon: <Activity className="w-4 h-4" /> },
  ];

  const systemNavItems = [
    { id: 'settings' as NavigationTab, label: 'Settings', icon: <Settings className="w-4 h-4" /> },
  ];

  const handleSelect = (tab: NavigationTab) => {
    onSelectTab(tab);
    onCloseMobile?.();
  };

  const renderNavGroup = (
    title: string,
    items: { id: NavigationTab; label: string; icon: React.ReactNode; visible?: boolean }[]
  ) => (
    <div className="flex flex-col gap-0.5">
      {!collapsed && (
        <span className="px-3 text-[10px] font-semibold uppercase tracking-widest text-obsidian-muted mb-1">
          {title}
        </span>
      )}
      {items
        .filter((i) => i.visible !== false)
        .map((item) => {
          const isActive = activeTab === item.id;
          return (
            <button
              key={item.id}
              onClick={() => handleSelect(item.id)}
              className={`flex items-center gap-2.5 px-3 py-2 rounded-lg text-xs font-medium transition-colors group relative ${
                isActive
                  ? 'bg-obsidian-surface-2 text-obsidian-text font-semibold border border-obsidian-border'
                  : 'text-obsidian-text-secondary hover:text-obsidian-text hover:bg-obsidian-hover/60 border border-transparent'
              }`}
              title={collapsed ? item.label : undefined}
              data-testid={`nav-${item.id}`}
            >
              {isActive && (
                <span className="absolute left-0 top-1.5 bottom-1.5 w-0.5 rounded-r bg-obsidian-action" />
              )}
              <span
                className={`shrink-0 transition-colors ${
                  isActive ? 'text-obsidian-text' : 'text-obsidian-muted group-hover:text-obsidian-text-secondary'
                }`}
              >
                {item.icon}
              </span>
              {!collapsed && <span className="truncate">{item.label}</span>}
            </button>
          );
        })}
    </div>
  );

  const sidebarContent = (
    <aside
      className={`h-screen sticky top-0 flex flex-col bg-obsidian-sidebar border-r border-obsidian-border-subtle transition-all duration-200 select-none ${
        collapsed ? 'w-16' : 'w-60'
      }`}
    >
      {/* Brand Header */}
      <div className="h-14 flex items-center justify-between px-3.5 border-b border-obsidian-border-subtle shrink-0">
        <button
          onClick={() => handleSelect('dashboard')}
          className="focus:outline-none flex items-center"
        >
          <Logo size={collapsed ? 'sm' : 'md'} showTagline={!collapsed} />
        </button>
        {onToggleCollapse && (
          <button
            onClick={onToggleCollapse}
            className="hidden md:inline-flex p-1 rounded text-obsidian-muted hover:text-obsidian-text hover:bg-obsidian-hover transition-colors"
            title={collapsed ? 'Expand Sidebar' : 'Collapse Sidebar'}
            aria-label={collapsed ? 'Expand Sidebar' : 'Collapse Sidebar'}
          >
            {collapsed ? <ChevronRight className="w-3.5 h-3.5" /> : <ChevronLeft className="w-3.5 h-3.5" />}
          </button>
        )}
        {onCloseMobile && (
          <button
            onClick={onCloseMobile}
            className="md:hidden p-1 rounded text-obsidian-muted hover:text-obsidian-text hover:bg-obsidian-hover transition-colors"
            aria-label="Close navigation menu"
          >
            <X className="w-4 h-4" />
          </button>
        )}
      </div>

      {/* Navigation Sections */}
      <div className="flex-1 overflow-y-auto px-2 py-3.5 flex flex-col gap-5">
        {renderNavGroup('Workspace', workspaceNavItems)}
        {renderNavGroup('Intelligence', intelligenceNavItems)}
        {renderNavGroup('Operations', operationsNavItems)}
        {renderNavGroup('System', systemNavItems)}
      </div>

      {/* Bottom Trust Indicator */}
      <div className="p-2.5 border-t border-obsidian-border-subtle shrink-0">
        {!collapsed && (
          <div className="p-2 rounded-lg bg-obsidian-surface border border-obsidian-border-subtle text-[10px] text-obsidian-text-secondary flex items-center justify-between">
            <span className="flex items-center gap-1.5 font-medium text-obsidian-text">
              <span className="w-1.5 h-1.5 rounded-full bg-obsidian-success" />
              Obsidian V2
            </span>
            <span className="font-mono text-obsidian-muted text-[9px]">v2.0.0-rc1</span>
          </div>
        )}
      </div>
    </aside>
  );

  return (
    <>
      {/* Desktop Persistent Sidebar */}
      <div className="hidden md:block shrink-0">{sidebarContent}</div>

      {/* Mobile Slide-Over Drawer */}
      {mobileOpen && (
        <div className="fixed inset-0 z-50 md:hidden flex">
          <div
            className="fixed inset-0 bg-black/60 backdrop-blur-sm"
            onClick={onCloseMobile}
            aria-hidden="true"
          />
          <div className="relative z-10">{sidebarContent}</div>
        </div>
      )}
    </>
  );
};
