import React, { useState } from 'react';
import {
  FlaskConical,
  Play,
  Square,
  CheckCircle2,
  AlertTriangle,
  Clock,
  Network,
  FileText,
  RefreshCw,
} from 'lucide-react';
import { api } from '../../api/client';
import { Card } from '../../design-system/Card';
import { Button } from '../../design-system/Button';
import { Badge } from '../../design-system/Badge';

export interface ResearchStudioViewProps {
  initialQuery?: string;
  onOpenTruthGraph?: (sessionId: string) => void;
}

interface ResearchStep {
  step_id: string;
  step_type: string;
  status: string;
}

interface ResearchSessionResult {
  session_id: string;
  tenant_id: string;
  status: string;
  plan_id?: string | null;
  steps?: ResearchStep[];
  audit_trail?: Array<Record<string, unknown>>;
  final_report?: string | Record<string, any> | null;
}

export const ResearchStudioView: React.FC<ResearchStudioViewProps> = ({
  initialQuery = '',
  onOpenTruthGraph,
}) => {
  const [query, setQuery] = useState(initialQuery);
  const [maxSteps, setMaxSteps] = useState(12);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [session, setSession] = useState<ResearchSessionResult | null>(null);
  const [history, setHistory] = useState<ResearchSessionResult[]>([]);

  const handleRunResearch = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!query.trim()) return;
    setLoading(true);
    setError(null);
    try {
      const result: ResearchSessionResult = await api.createResearchSession(query.trim(), maxSteps);
      setSession(result);
      setHistory((prev) => [result, ...prev.filter((h) => h.session_id !== result.session_id)]);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to execute research session.');
    } finally {
      setLoading(false);
    }
  };

  const handleRefreshSession = async () => {
    if (!session?.session_id) return;
    setLoading(true);
    try {
      const updated = await api.getResearchSession(session.session_id);
      setSession((prev) => ({ ...prev, ...updated }));
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to refresh session.');
    } finally {
      setLoading(false);
    }
  };

  const handleCancelSession = async () => {
    if (!session?.session_id) return;
    setLoading(true);
    try {
      const res = await api.cancelResearchSession(session.session_id);
      setSession((prev) => (prev ? { ...prev, status: res.status } : null));
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to cancel session.');
    } finally {
      setLoading(false);
    }
  };

  const suggestedQueries = [
    'Compare Apple FY2025 revenue and operating margin against prior fiscal year with verified citations.',
    'Analyze cash and cash equivalents and compute net debt using deterministic arithmetic.',
    'Identify any conflicting revenue figures across uploaded filings and SEC EDGAR metadata.',
  ];

  return (
    <div className="flex flex-col gap-5 animate-fade-in" data-testid="research-studio-view">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h1 className="text-xl font-semibold text-obsidian-text tracking-tight flex items-center gap-2">
            <FlaskConical className="w-5 h-5 text-obsidian-text-secondary" />
            Research Studio
          </h1>
          <p className="text-xs text-obsidian-text-secondary mt-0.5">
            Bounded agentic financial research with query compilation, corrective RAG, and deterministic verification.
          </p>
        </div>
        {session?.session_id && onOpenTruthGraph && (
          <Button
            variant="secondary"
            size="sm"
            onClick={() => onOpenTruthGraph(session.session_id)}
            icon={<Network className="w-3.5 h-3.5" />}
          >
            Inspect Truth Graph
          </Button>
        )}
      </div>

      {/* Query Composer */}
      <Card title="Research Task" subtitle="Configure a bounded multi-step research session">
        <form onSubmit={handleRunResearch} className="flex flex-col gap-3">
          <textarea
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            rows={3}
            placeholder="Enter a multi-step financial research objective..."
            className="w-full rounded-lg bg-obsidian-bg border border-obsidian-border px-3.5 py-2.5 text-sm text-obsidian-text placeholder-obsidian-muted focus:outline-none focus:border-obsidian-text-secondary resize-y"
            data-testid="research-query-input"
          />

          <div className="flex flex-wrap items-center justify-between gap-3">
            <div className="flex items-center gap-3">
              <label className="text-xs text-obsidian-text-secondary flex items-center gap-2">
                <span>Step Budget:</span>
                <input
                  type="number"
                  min={1}
                  max={20}
                  value={maxSteps}
                  onChange={(e) => setMaxSteps(Number(e.target.value) || 12)}
                  className="w-16 rounded-md bg-obsidian-bg border border-obsidian-border px-2 py-1 text-xs font-mono text-obsidian-text"
                />
              </label>
            </div>

            <div className="flex items-center gap-2">
              {session && (
                <>
                  <Button
                    type="button"
                    variant="outline"
                    size="sm"
                    onClick={handleRefreshSession}
                    disabled={loading}
                    icon={<RefreshCw className="w-3.5 h-3.5" />}
                  >
                    Refresh
                  </Button>
                  <Button
                    type="button"
                    variant="outline"
                    size="sm"
                    onClick={handleCancelSession}
                    disabled={loading || session.status === 'cancelled'}
                    icon={<Square className="w-3.5 h-3.5" />}
                  >
                    Cancel
                  </Button>
                </>
              )}
              <Button
                type="submit"
                variant="primary"
                size="sm"
                loading={loading}
                disabled={!query.trim()}
                icon={<Play className="w-3.5 h-3.5" />}
                data-testid="run-research-btn"
              >
                Run Research
              </Button>
            </div>
          </div>

          <div className="flex flex-wrap gap-1.5 pt-1">
            {suggestedQueries.map((sq, idx) => (
              <button
                key={idx}
                type="button"
                onClick={() => setQuery(sq)}
                className="text-[11px] px-2.5 py-1 rounded-md bg-obsidian-surface-2 hover:bg-obsidian-hover border border-obsidian-border-subtle text-obsidian-text-secondary hover:text-obsidian-text transition-colors text-left"
              >
                {sq}
              </button>
            ))}
          </div>
        </form>
      </Card>

      {error && (
        <div className="p-3.5 rounded-xl bg-obsidian-surface border border-obsidian-error/50 text-obsidian-error text-xs flex items-center gap-2">
          <AlertTriangle className="w-4 h-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {/* Active Session Results */}
      {session && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
          {/* Plan & Steps */}
          <Card
            className="lg:col-span-1"
            title="Execution Plan"
            subtitle={`Session ${session.session_id.slice(0, 12)}`}
            badge={
              <Badge
                variant={
                  session.status === 'completed'
                    ? 'emerald'
                    : session.status === 'failed'
                    ? 'rose'
                    : 'amber'
                }
                size="xs"
              >
                {session.status}
              </Badge>
            }
          >
            <div className="flex flex-col gap-2">
              {session.steps && session.steps.length > 0 ? (
                session.steps.map((step, i) => (
                  <div
                    key={step.step_id || i}
                    className="p-2.5 rounded-lg bg-obsidian-surface-2 border border-obsidian-border-subtle flex items-center justify-between gap-2"
                  >
                    <div className="flex items-center gap-2 min-w-0">
                      {step.status === 'completed' ? (
                        <CheckCircle2 className="w-3.5 h-3.5 text-obsidian-success shrink-0" />
                      ) : (
                        <Clock className="w-3.5 h-3.5 text-obsidian-muted shrink-0" />
                      )}
                      <span className="text-xs font-mono text-obsidian-text truncate">
                        {step.step_type}
                      </span>
                    </div>
                    <Badge variant="slate" size="xs">
                      {step.status}
                    </Badge>
                  </div>
                ))
              ) : (
                <p className="text-xs text-obsidian-muted">No plan steps recorded.</p>
              )}
            </div>
          </Card>

          {/* Final Synthesized Report */}
          <Card
            className="lg:col-span-2"
            title="Verified Research Synthesis"
            subtitle={session.plan_id ? `Plan ID: ${session.plan_id}` : undefined}
            actions={<FileText className="w-4 h-4 text-obsidian-muted" />}
          >
            {session.final_report ? (
              typeof session.final_report === 'string' ? (
                <div className="prose prose-sm max-w-none text-obsidian-text whitespace-pre-wrap text-xs leading-relaxed font-sans">
                  {session.final_report}
                </div>
              ) : (
                <div className="flex flex-col gap-3 text-xs">
                  {session.final_report.objective && (
                    <div className="p-3 rounded-lg bg-obsidian-surface-2 border border-obsidian-border-subtle">
                      <span className="text-[10px] font-mono uppercase text-obsidian-muted block mb-1">
                        Compiled Objective
                      </span>
                      <p className="text-obsidian-text font-medium">{String(session.final_report.objective)}</p>
                    </div>
                  )}
                  <div className="grid grid-cols-2 sm:grid-cols-4 gap-2">
                    <div className="p-2.5 rounded-lg bg-obsidian-surface-2 border border-obsidian-border-subtle">
                      <span className="text-[10px] text-obsidian-muted block">Sufficiency</span>
                      <span className="font-mono font-semibold text-obsidian-text">
                        {String(session.final_report.sufficiency || '—')}
                      </span>
                    </div>
                    <div className="p-2.5 rounded-lg bg-obsidian-surface-2 border border-obsidian-border-subtle">
                      <span className="text-[10px] text-obsidian-muted block">Evidence Items</span>
                      <span className="font-mono font-semibold text-obsidian-text">
                        {Number(session.final_report.evidence_count ?? 0)}
                      </span>
                    </div>
                    <div className="p-2.5 rounded-lg bg-obsidian-surface-2 border border-obsidian-border-subtle">
                      <span className="text-[10px] text-obsidian-muted block">Calculations</span>
                      <span className="font-mono font-semibold text-obsidian-text">
                        {Array.isArray(session.final_report.calculations) ? session.final_report.calculations.length : 0}
                      </span>
                    </div>
                    <div className="p-2.5 rounded-lg bg-obsidian-surface-2 border border-obsidian-border-subtle">
                      <span className="text-[10px] text-obsidian-muted block">Conflicts</span>
                      <span className="font-mono font-semibold text-obsidian-text">
                        {Array.isArray(session.final_report.conflicts) ? session.final_report.conflicts.length : 0}
                      </span>
                    </div>
                  </div>
                  {session.final_report.sufficiency_reason && (
                    <p className="text-obsidian-text-secondary">
                      {String(session.final_report.sufficiency_reason)}
                    </p>
                  )}
                </div>
              )
            ) : (
              <p className="text-xs text-obsidian-muted">
                No final report generated for this session yet.
              </p>
            )}
          </Card>
        </div>
      )}

      {/* Session History */}
      {history.length > 0 && (
        <Card title="Recent Sessions (Current Workspace)" subtitle="Click a session to inspect">
          <div className="flex flex-col gap-1.5">
            {history.map((item) => (
              <button
                key={item.session_id}
                onClick={() => setSession(item)}
                className="w-full flex items-center justify-between px-3 py-2 rounded-lg bg-obsidian-surface-2 hover:bg-obsidian-hover border border-obsidian-border-subtle text-xs transition-colors"
              >
                <span className="font-mono text-obsidian-text">{item.session_id}</span>
                <div className="flex items-center gap-2">
                  <span className="text-obsidian-muted font-mono">
                    {item.steps?.length || 0} steps
                  </span>
                  <Badge variant="outline" size="xs">
                    {item.status}
                  </Badge>
                </div>
              </button>
            ))}
          </div>
        </Card>
      )}
    </div>
  );
};
