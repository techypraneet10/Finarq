import React, { useState, useEffect } from 'react';
import {
  Search,
  FileText,
  TrendingUp,
  Sparkles,
  CheckCircle2,
  Shield,
  Activity,
  ArrowRight,
  Command,
  FlaskConical,
  Network,
  Plug,
  Landmark,
  Cpu,
} from 'lucide-react';
import { NavigationTab } from './Sidebar';

export interface CommandPaletteProps {
  isOpen: boolean;
  onClose: () => void;
  onNavigate: (tab: NavigationTab, param?: string) => void;
}

export const CommandPalette: React.FC<CommandPaletteProps> = ({
  isOpen,
  onClose,
  onNavigate,
}) => {
  const [search, setSearch] = useState('');

  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key === 'k') {
        e.preventDefault();
        if (isOpen) onClose();
      }
      if (e.key === 'Escape' && isOpen) {
        onClose();
      }
    };
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [isOpen, onClose]);

  if (!isOpen) return null;

  const quickItems = [
    { type: 'Workspace', title: 'Overview', tab: 'dashboard' as NavigationTab, icon: <Activity className="w-4 h-4" /> },
    { type: 'Workspace', title: 'Ask FINARQ', tab: 'ask' as NavigationTab, icon: <Sparkles className="w-4 h-4" /> },
    { type: 'Workspace', title: 'Documents Repository', tab: 'documents' as NavigationTab, icon: <FileText className="w-4 h-4" /> },
    { type: 'Workspace', title: 'Research Studio (Agentic)', tab: 'research_studio' as NavigationTab, icon: <FlaskConical className="w-4 h-4" /> },
    { type: 'Workspace', title: 'Financial Analytics', tab: 'analysis' as NavigationTab, icon: <TrendingUp className="w-4 h-4" /> },
    { type: 'Intelligence', title: 'Financial Truth Graph', tab: 'truth_graph' as NavigationTab, icon: <Network className="w-4 h-4" /> },
    { type: 'Intelligence', title: 'MCP Connectors', tab: 'datasources' as NavigationTab, icon: <Plug className="w-4 h-4" /> },
    { type: 'Intelligence', title: 'SEC EDGAR', tab: 'edgar' as NavigationTab, icon: <Landmark className="w-4 h-4" /> },
    { type: 'Operations', title: 'Evaluation Lab', tab: 'evaluation' as NavigationTab, icon: <CheckCircle2 className="w-4 h-4" /> },
    { type: 'Operations', title: 'LLMOps', tab: 'llmops' as NavigationTab, icon: <Cpu className="w-4 h-4" /> },
    { type: 'Operations', title: 'Activity & Audit', tab: 'admin' as NavigationTab, icon: <Shield className="w-4 h-4" /> },
    { type: 'Operations', title: 'Ingestion Jobs', tab: 'jobs' as NavigationTab, icon: <Activity className="w-4 h-4" /> },
  ];

  const filtered = quickItems.filter(
    (i) =>
      !search ||
      i.title.toLowerCase().includes(search.toLowerCase()) ||
      i.type.toLowerCase().includes(search.toLowerCase())
  );

  return (
    <div
      className="fixed inset-0 bg-black/75 backdrop-blur-sm z-50 flex items-start justify-center pt-20 px-4 animate-fade-in"
      onClick={onClose}
    >
      <div
        className="w-full max-w-2xl bg-obsidian-surface border border-obsidian-border rounded-2xl shadow-panel overflow-hidden flex flex-col text-obsidian-text"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex items-center gap-3 px-4 py-3.5 border-b border-obsidian-border-subtle bg-obsidian-bg">
          <Search className="w-4 h-4 text-obsidian-text-secondary shrink-0" />
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search workspace views, research tools, or operations..."
            autoFocus
            className="flex-1 bg-transparent text-obsidian-text placeholder-obsidian-muted text-sm focus:outline-none"
          />
          <kbd className="px-2 py-0.5 rounded bg-obsidian-surface-2 text-[10px] font-mono text-obsidian-muted border border-obsidian-border-subtle">
            ESC
          </kbd>
        </div>

        <div className="max-h-96 overflow-y-auto p-2 flex flex-col gap-1">
          {filtered.length > 0 ? (
            filtered.map((item, idx) => (
              <button
                key={idx}
                onClick={() => {
                  onNavigate(item.tab);
                  onClose();
                }}
                className="w-full flex items-center justify-between px-3 py-2.5 rounded-lg hover:bg-obsidian-hover text-left transition-colors group"
              >
                <div className="flex items-center gap-3 min-w-0">
                  <div className="p-1.5 rounded-md bg-obsidian-surface-2 border border-obsidian-border-subtle text-obsidian-text-secondary group-hover:text-obsidian-text shrink-0">
                    {item.icon}
                  </div>
                  <div className="flex flex-col min-w-0">
                    <span className="text-xs font-medium text-obsidian-text truncate">
                      {item.title}
                    </span>
                    <span className="text-[10px] text-obsidian-muted font-mono uppercase">
                      {item.type}
                    </span>
                  </div>
                </div>
                <ArrowRight className="w-3.5 h-3.5 text-obsidian-muted group-hover:text-obsidian-text opacity-0 group-hover:opacity-100 transition-opacity shrink-0" />
              </button>
            ))
          ) : (
            <div className="py-10 text-center text-xs text-obsidian-muted">
              No matching commands found for &ldquo;{search}&rdquo;
            </div>
          )}
        </div>

        <div className="px-4 py-2 border-t border-obsidian-border-subtle bg-obsidian-bg flex items-center justify-between text-[10px] text-obsidian-muted font-mono">
          <span className="flex items-center gap-1.5">
            <Command className="w-3 h-3" /> FINARQ Obsidian Command
          </span>
          <span>ESC to close</span>
        </div>
      </div>
    </div>
  );
};
