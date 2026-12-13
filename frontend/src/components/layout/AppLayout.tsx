import React, { useState, useEffect } from 'react';
import { Sidebar, NavigationTab } from './Sidebar';
import { Header } from './Header';
import { CommandPalette } from './CommandPalette';
import { EvidenceDrawer } from '../evidence/EvidenceDrawer';
import { useWorkspace } from '../../context/WorkspaceContext';
import { Alert } from '../../design-system/Alert';

export interface AppLayoutProps {
  activeTab: NavigationTab;
  onSelectTab: (tab: NavigationTab, param?: string) => void;
  children: React.ReactNode;
  onOpenUpload?: () => void;
  onNavigateToDocument?: (documentId: string, pageNumber?: number) => void;
}

export const AppLayout: React.FC<AppLayoutProps> = ({
  activeTab,
  onSelectTab,
  children,
  onOpenUpload,
  onNavigateToDocument,
}) => {
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);
  const [mobileSidebarOpen, setMobileSidebarOpen] = useState(false);
  const [isCommandPaletteOpen, setIsCommandPaletteOpen] = useState(false);
  const { notification, clearNotification } = useWorkspace();

  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key === 'k') {
        e.preventDefault();
        setIsCommandPaletteOpen((prev) => !prev);
      }
    };
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, []);

  return (
    <div className="flex min-h-screen bg-obsidian-bg text-obsidian-text font-sans">
      <Sidebar
        activeTab={activeTab}
        onSelectTab={onSelectTab}
        collapsed={sidebarCollapsed}
        onToggleCollapse={() => setSidebarCollapsed(!sidebarCollapsed)}
        mobileOpen={mobileSidebarOpen}
        onCloseMobile={() => setMobileSidebarOpen(false)}
      />

      <div className="flex-1 flex flex-col min-w-0 bg-obsidian-bg">
        <Header
          activeTab={activeTab}
          onOpenUpload={onOpenUpload}
          onGlobalSearch={() => setIsCommandPaletteOpen(true)}
          onOpenMobileMenu={() => setMobileSidebarOpen(true)}
        />

        {notification && (
          <div className="px-6 pt-3">
            <Alert
              variant={
                notification.type === 'error'
                  ? 'error'
                  : notification.type === 'success'
                  ? 'success'
                  : 'info'
              }
              onClose={clearNotification}
            >
              {notification.message}
            </Alert>
          </div>
        )}

        <main className="flex-1 p-4 md:p-6 overflow-y-auto max-w-[1600px] w-full mx-auto">
          {children}
        </main>
      </div>

      <EvidenceDrawer onNavigateToDocument={onNavigateToDocument} />

      <CommandPalette
        isOpen={isCommandPaletteOpen}
        onClose={() => setIsCommandPaletteOpen(false)}
        onNavigate={(tab, param) => {
          onSelectTab(tab, param);
        }}
      />
    </div>
  );
};
