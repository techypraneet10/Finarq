import React, { useState, useEffect } from 'react';
import { Network, Search, AlertTriangle, CheckCircle2 } from 'lucide-react';
import { api } from '../../api/client';
import { Card } from '../../design-system/Card';
import { Button } from '../../design-system/Button';
import { Badge } from '../../design-system/Badge';

export interface TruthGraphViewProps {
  initialSessionId?: string | null;
}

export const TruthGraphView: React.FC<TruthGraphViewProps> = ({ initialSessionId = null }) => {
  const [sessionId, setSessionId] = useState(initialSessionId || '');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [graphData, setGraphData] = useState<Record<string, unknown> | null>(null);

  const loadGraph = async (id: string) => {
    if (!id.trim()) return;
    setLoading(true);
    setError(null);
    try {
      const data = await api.getResearchGraph(id.trim());
      setGraphData(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unable to load Truth Graph for session.');
      setGraphData(null);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (initialSessionId) {
      setSessionId(initialSessionId);
      loadGraph(initialSessionId);
    }
  }, [initialSessionId]);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    loadGraph(sessionId);
  };

  const facts = Array.isArray((graphData as any)?.facts) ? (graphData as any).facts : [];
  const conflicts = Array.isArray((graphData as any)?.conflicts) ? (graphData as any).conflicts : [];

  return (
    <div className="flex flex-col gap-5 animate-fade-in" data-testid="truth-graph-view">
      <div>
        <h1 className="text-xl font-semibold text-obsidian-text tracking-tight flex items-center gap-2">
          <Network className="w-5 h-5 text-obsidian-text-secondary" />
          Financial Truth Graph
        </h1>
        <p className="text-xs text-obsidian-text-secondary mt-0.5">
          Inspect verified financial facts, temporal consistency, and cross-source conflicts for a research session.
        </p>
      </div>

      <Card title="Load Session Graph" subtitle="Query GET /api/v1/research/sessions/{session_id}/graph">
        <form onSubmit={handleSubmit} className="flex flex-col sm:flex-row gap-2.5">
          <input
            type="text"
            value={sessionId}
            onChange={(e) => setSessionId(e.target.value)}
            placeholder="Enter research session ID..."
            className="flex-1 rounded-lg bg-obsidian-bg border border-obsidian-border px-3 py-2 text-xs font-mono text-obsidian-text placeholder-obsidian-muted focus:outline-none"
          />
          <Button
            type="submit"
            variant="primary"
            size="sm"
            loading={loading}
            disabled={!sessionId.trim()}
            icon={<Search className="w-3.5 h-3.5" />}
          >
            Load Graph
          </Button>
        </form>
      </Card>

      {error && (
        <div className="p-3.5 rounded-xl bg-obsidian-surface border border-obsidian-error/50 text-obsidian-error text-xs flex items-center gap-2">
          <AlertTriangle className="w-4 h-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {graphData && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
          <Card
            title="Verified Facts"
            badge={<Badge variant="emerald" size="xs">{facts.length} facts</Badge>}
          >
            {facts.length > 0 ? (
              <div className="flex flex-col gap-2">
                {facts.map((fact: any, idx: number) => (
                  <div
                    key={idx}
                    className="p-3 rounded-lg bg-obsidian-surface-2 border border-obsidian-border-subtle text-xs flex flex-col gap-1"
                  >
                    <div className="flex items-center justify-between">
                      <span className="font-semibold text-obsidian-text flex items-center gap-1.5">
                        <CheckCircle2 className="w-3.5 h-3.5 text-obsidian-success" />
                        {fact.metric || fact.label || `Fact #${idx + 1}`}
                      </span>
                      <span className="font-mono text-obsidian-text">
                        {fact.value !== undefined ? String(fact.value) : '—'}
                      </span>
                    </div>
                    {fact.period && (
                      <span className="text-[11px] font-mono text-obsidian-muted">
                        Period: {fact.period}
                      </span>
                    )}
                  </div>
                ))}
              </div>
            ) : (
              <pre className="text-xs font-mono text-obsidian-text-secondary bg-obsidian-bg p-3 rounded-lg border border-obsidian-border-subtle overflow-x-auto">
                {JSON.stringify(graphData, null, 2)}
              </pre>
            )}
          </Card>

          <Card
            title="Detected Conflicts"
            badge={
              <Badge variant={conflicts.length > 0 ? 'amber' : 'slate'} size="xs">
                {conflicts.length} conflicts
              </Badge>
            }
          >
            {conflicts.length > 0 ? (
              <div className="flex flex-col gap-2">
                {conflicts.map((conflict: any, idx: number) => (
                  <div
                    key={idx}
                    className="p-3 rounded-lg bg-obsidian-surface-2 border border-obsidian-warning/40 text-xs text-obsidian-text"
                  >
                    {JSON.stringify(conflict)}
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-xs text-obsidian-muted">
                No conflicting financial values detected in this Truth Graph snapshot.
              </p>
            )}
          </Card>
        </div>
      )}
    </div>
  );
};
