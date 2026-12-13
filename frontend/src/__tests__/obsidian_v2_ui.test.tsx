import React from 'react';
import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { ThemeProvider, useTheme } from '../context/ThemeContext';
import { Sidebar } from '../components/layout/Sidebar';
import { ResearchStudioView } from '../components/research/ResearchStudioView';
import { DataSourcesView } from '../components/datasources/DataSourcesView';
import { LlmopsView } from '../components/llmops/LlmopsView';
import { api } from '../api/client';

vi.mock('../context/AuthContext', () => ({
  useAuth: () => ({
    hasPermission: () => true,
    role: 'admin',
    user: { email: 'analyst@finarq.io' },
    activeTenantId: 'tenant-1234',
    logout: vi.fn(),
  }),
}));

const ThemeProbe: React.FC = () => {
  const { theme, toggleTheme } = useTheme();
  return (
    <button onClick={toggleTheme} data-testid="probe-btn">
      {theme}
    </button>
  );
};

describe('FINARQ Obsidian V2 UI', () => {
  beforeEach(() => {
    localStorage.clear();
    document.documentElement.classList.remove('light', 'dark');
    vi.restoreAllMocks();
  });

  it('defaults to Obsidian dark theme and toggles cleanly to light', () => {
    render(
      <ThemeProvider>
        <ThemeProbe />
      </ThemeProvider>
    );
    const btn = screen.getByTestId('probe-btn');
    expect(btn.textContent).toBe('dark');
    expect(document.documentElement.classList.contains('dark')).toBe(true);

    fireEvent.click(btn);
    expect(btn.textContent).toBe('light');
    expect(document.documentElement.classList.contains('light')).toBe(true);
    expect(localStorage.getItem('fin_theme')).toBe('light');
  });

  it('renders grouped Obsidian sidebar navigation and triggers V2 tab selection', () => {
    const onSelectTab = vi.fn();
    render(<Sidebar activeTab="dashboard" onSelectTab={onSelectTab} />);

    expect(screen.getByText('Workspace')).toBeInTheDocument();
    expect(screen.getByText('Intelligence')).toBeInTheDocument();
    expect(screen.getByText('Operations')).toBeInTheDocument();
    expect(screen.getByText('System')).toBeInTheDocument();

    fireEvent.click(screen.getByTestId('nav-research_studio'));
    expect(onSelectTab).toHaveBeenCalledWith('research_studio');

    fireEvent.click(screen.getByTestId('nav-llmops'));
    expect(onSelectTab).toHaveBeenCalledWith('llmops');
  });

  it('executes agentic research session in ResearchStudioView', async () => {
    const createSpy = vi.spyOn(api, 'createResearchSession').mockResolvedValue({
      session_id: 'sess-obsidian-001',
      tenant_id: 'tenant-1234',
      status: 'completed',
      plan_id: 'plan-1',
      steps: [{ step_id: 's1', step_type: 'compile_query', status: 'completed' }],
      final_report: 'Verified revenue growth is 12.50%.',
    });

    render(<ResearchStudioView />);
    const input = screen.getByTestId('research-query-input');
    fireEvent.change(input, { target: { value: 'Verify revenue growth' } });
    fireEvent.click(screen.getByTestId('run-research-btn'));

    await waitFor(() => {
      expect(createSpy).toHaveBeenCalledWith('Verify revenue growth', 12);
      expect(screen.getByText('Verified revenue growth is 12.50%.')).toBeInTheDocument();
    });
  });

  it('loads and toggles MCP connectors in DataSourcesView', async () => {
    vi.spyOn(api, 'listConnectors').mockResolvedValue({
      connectors: [
        {
          connector_id: 'sec-edgar',
          name: 'SEC EDGAR Official API',
          description: 'Read-only filing discovery',
          enabled: true,
          read_only: true,
          allowed_tools: ['sec_lookup_cik'],
        },
      ],
    });
    vi.spyOn(api, 'getConnectorAudit').mockResolvedValue({ entries: [] });
    const disableSpy = vi.spyOn(api, 'disableConnector').mockResolvedValue({
      connector_id: 'sec-edgar',
      enabled: false,
    });

    render(<DataSourcesView />);
    await waitFor(() => {
      expect(screen.getByText('SEC EDGAR Official API')).toBeInTheDocument();
    });

    fireEvent.click(screen.getByRole('button', { name: /disable/i }));
    await waitFor(() => {
      expect(disableSpy).toHaveBeenCalledWith('sec-edgar');
    });
  });

  it('renders models, prompts, and usage ledger in LlmopsView', async () => {
    vi.spyOn(api, 'listLlmopsModels').mockResolvedValue({
      models: [
        {
          provider: 'gemini',
          model_id: 'gemini-3.5-flash-lite',
          modalities: ['text', 'image'],
          is_external: true,
        },
      ],
    });
    vi.spyOn(api, 'listPrompts').mockResolvedValue({
      prompts: [
        {
          prompt_id: 'financial_qa_grounded',
          version: '1.0.0',
          category: 'financial_qa',
          status: 'active',
        },
      ],
    });
    vi.spyOn(api, 'getUsageSummary').mockResolvedValue({ total_cost_usd: 0.0125 });
    vi.spyOn(api, 'listLlmopsFeedback').mockResolvedValue({ feedback: [] });

    render(<LlmopsView />);
    await waitFor(() => {
      expect(screen.getByText('gemini-3.5-flash-lite')).toBeInTheDocument();
      expect(screen.getByText('financial_qa_grounded')).toBeInTheDocument();
      expect(screen.getByText('$0.0125')).toBeInTheDocument();
    });
  });
});
