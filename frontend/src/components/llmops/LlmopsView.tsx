import React, { useState, useEffect } from 'react';
import { Cpu, CheckCircle2, RefreshCw, MessageSquarePlus, AlertTriangle } from 'lucide-react';
import { api } from '../../api/client';
import { Card } from '../../design-system/Card';
import { Button } from '../../design-system/Button';
import { Badge } from '../../design-system/Badge';

export const LlmopsView: React.FC = () => {
  const [models, setModels] = useState<any[]>([]);
  const [prompts, setPrompts] = useState<any[]>([]);
  const [usage, setUsage] = useState<any>(null);
  const [feedbackList, setFeedbackList] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [fbSession, setFbSession] = useState('');
  const [fbCategory, setFbCategory] = useState('accuracy');
  const [fbComment, setFbComment] = useState('');

  const loadAll = async () => {
    setLoading(true);
    setError(null);
    try {
      const [mRes, pRes, uRes, fRes] = await Promise.all([
        api.listLlmopsModels(),
        api.listPrompts(),
        api.getUsageSummary(),
        api.listLlmopsFeedback().catch(() => ({ feedback: [] })),
      ]);
      setModels(mRes.models || []);
      setPrompts(pRes.prompts || []);
      setUsage(uRes || null);
      setFeedbackList(fRes.feedback || fRes.items || []);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load LLMOps telemetry.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadAll();
  }, []);

  const handleActivatePrompt = async (promptId: string, version: string) => {
    try {
      await api.activatePrompt(promptId, version);
      await loadAll();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to activate prompt version.');
    }
  };

  const handleSubmitFeedback = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!fbSession.trim() || !fbComment.trim()) return;
    try {
      await api.submitLlmopsFeedback(fbSession.trim(), fbCategory, fbComment.trim());
      setFbComment('');
      await loadAll();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to submit feedback.');
    }
  };

  return (
    <div className="flex flex-col gap-5 animate-fade-in" data-testid="llmops-view">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h1 className="text-xl font-semibold text-obsidian-text tracking-tight flex items-center gap-2">
            <Cpu className="w-5 h-5 text-obsidian-text-secondary" />
            LLMOps &amp; Model Governance
          </h1>
          <p className="text-xs text-obsidian-text-secondary mt-0.5">
            Model registry, prompt version lifecycle, tenant token/cost ledger, and analyst feedback.
          </p>
        </div>
        <Button
          variant="outline"
          size="sm"
          onClick={loadAll}
          loading={loading}
          icon={<RefreshCw className="w-3.5 h-3.5" />}
        >
          Refresh
        </Button>
      </div>

      {error && (
        <div className="p-3.5 rounded-xl bg-obsidian-surface border border-obsidian-error/50 text-obsidian-error text-xs flex items-center gap-2">
          <AlertTriangle className="w-4 h-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {/* Usage Ledger Summary */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <Card title="Registered Models">
          <div className="text-2xl font-semibold font-mono-num text-obsidian-text">{models.length}</div>
        </Card>
        <Card title="Prompt Versions">
          <div className="text-2xl font-semibold font-mono-num text-obsidian-text">{prompts.length}</div>
        </Card>
        <Card title="Total Recorded Cost (USD)">
          <div className="text-2xl font-semibold font-mono-num text-obsidian-text">
            ${Number(usage?.total_cost_usd || 0).toFixed(4)}
          </div>
        </Card>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
        {/* Models */}
        <Card title="Model Registry" subtitle="Capabilities & external transfer status">
          <div className="flex flex-col gap-2">
            {models.map((m, idx) => (
              <div
                key={`${m.provider}-${m.model_id}-${idx}`}
                className="p-3 rounded-lg bg-obsidian-surface-2 border border-obsidian-border-subtle flex items-center justify-between gap-3 text-xs"
              >
                <div className="flex flex-col min-w-0">
                  <span className="font-mono font-semibold text-obsidian-text truncate">
                    {m.model_id}
                  </span>
                  <span className="text-[11px] text-obsidian-muted">
                    Provider: {m.provider} &middot; Modalities: {(m.modalities || []).join(', ')}
                  </span>
                </div>
                <Badge variant={m.is_external ? 'amber' : 'emerald'} size="xs">
                  {m.is_external ? 'External' : 'Local/Mock'}
                </Badge>
              </div>
            ))}
            {models.length === 0 && !loading && (
              <p className="text-xs text-obsidian-muted">No models returned.</p>
            )}
          </div>
        </Card>

        {/* Prompts */}
        <Card title="Prompt Registry" subtitle="Versioned templates with activation control">
          <div className="flex flex-col gap-2">
            {prompts.map((p, idx) => (
              <div
                key={`${p.prompt_id}-${p.version}-${idx}`}
                className="p-3 rounded-lg bg-obsidian-surface-2 border border-obsidian-border-subtle flex items-center justify-between gap-3 text-xs"
              >
                <div className="flex flex-col min-w-0">
                  <div className="flex items-center gap-2">
                    <span className="font-mono font-semibold text-obsidian-text truncate">
                      {p.prompt_id}
                    </span>
                    <Badge variant="outline" size="xs">
                      v{p.version}
                    </Badge>
                  </div>
                  <span className="text-[11px] text-obsidian-muted truncate mt-0.5">
                    {p.category} &middot; {p.status}
                  </span>
                </div>
                {p.status === 'active' ? (
                  <Badge variant="emerald" size="xs" icon={<CheckCircle2 className="w-3 h-3" />}>
                    Active
                  </Badge>
                ) : (
                  <Button
                    variant="secondary"
                    size="xs"
                    onClick={() => handleActivatePrompt(p.prompt_id, p.version)}
                  >
                    Activate
                  </Button>
                )}
              </div>
            ))}
            {prompts.length === 0 && !loading && (
              <p className="text-xs text-obsidian-muted">No prompt templates registered.</p>
            )}
          </div>
        </Card>
      </div>

      {/* Feedback Submission */}
      <Card title="Analyst Feedback" subtitle="Submit quality observations linked to a session">
        <form onSubmit={handleSubmitFeedback} className="grid grid-cols-1 sm:grid-cols-4 gap-2.5">
          <input
            type="text"
            value={fbSession}
            onChange={(e) => setFbSession(e.target.value)}
            placeholder="Session ID"
            className="rounded-lg bg-obsidian-bg border border-obsidian-border px-3 py-2 text-xs font-mono text-obsidian-text focus:outline-none"
          />
          <select
            value={fbCategory}
            onChange={(e) => setFbCategory(e.target.value)}
            className="rounded-lg bg-obsidian-bg border border-obsidian-border px-3 py-2 text-xs text-obsidian-text focus:outline-none"
          >
            <option value="accuracy">Numerical Accuracy</option>
            <option value="citation">Citation Provenance</option>
            <option value="latency">Latency</option>
          </select>
          <input
            type="text"
            value={fbComment}
            onChange={(e) => setFbComment(e.target.value)}
            placeholder="Observation details..."
            className="rounded-lg bg-obsidian-bg border border-obsidian-border px-3 py-2 text-xs text-obsidian-text focus:outline-none"
          />
          <Button
            type="submit"
            variant="primary"
            size="sm"
            disabled={!fbSession.trim() || !fbComment.trim()}
            icon={<MessageSquarePlus className="w-3.5 h-3.5" />}
          >
            Submit Feedback
          </Button>
        </form>
        {feedbackList.length > 0 && (
          <div className="mt-3 pt-3 border-t border-obsidian-border-subtle flex flex-col gap-1.5">
            {feedbackList.slice(0, 5).map((fb: any, i: number) => (
              <div key={i} className="text-xs text-obsidian-text-secondary flex items-center justify-between">
                <span className="truncate">{fb.comment}</span>
                <Badge variant="slate" size="xs">{fb.category}</Badge>
              </div>
            ))}
          </div>
        )}
      </Card>
    </div>
  );
};
