import React, { useState, useEffect } from 'react';
import { Landmark, ShieldCheck, FlaskConical, RefreshCw } from 'lucide-react';
import { api } from '../../api/client';
import { Card } from '../../design-system/Card';
import { Button } from '../../design-system/Button';
import { Badge } from '../../design-system/Badge';

export interface EdgarWorkspaceViewProps {
  onLaunchResearch?: (query: string) => void;
}

interface ConnectorRecord {
  connector_id: string;
  name: string;
  description: string;
  enabled: boolean;
  read_only: boolean;
  allowed_tools: string[];
}

export const EdgarWorkspaceView: React.FC<EdgarWorkspaceViewProps> = ({ onLaunchResearch }) => {
  const [edgarConnector, setEdgarConnector] = useState<ConnectorRecord | null>(null);
  const [tickerQuery, setTickerQuery] = useState('AAPL');
  const [loading, setLoading] = useState(true);

  const loadStatus = async () => {
    setLoading(true);
    try {
      const res = await api.listConnectors();
      const found = (res.connectors || []).find((c: ConnectorRecord) => c.connector_id === 'sec-edgar');
      setEdgarConnector(found || null);
    } catch {
      setEdgarConnector(null);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadStatus();
  }, []);

  return (
    <div className="flex flex-col gap-5 animate-fade-in" data-testid="edgar-view">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h1 className="text-xl font-semibold text-obsidian-text tracking-tight flex items-center gap-2">
            <Landmark className="w-5 h-5 text-obsidian-text-secondary" />
            SEC EDGAR Connector
          </h1>
          <p className="text-xs text-obsidian-text-secondary mt-0.5">
            Read-only SEC EDGAR gateway status, allowed MCP tools, and direct research handoff.
          </p>
        </div>
        <Button
          variant="outline"
          size="sm"
          onClick={loadStatus}
          loading={loading}
          icon={<RefreshCw className="w-3.5 h-3.5" />}
        >
          Refresh Status
        </Button>
      </div>

      <Card
        title={edgarConnector?.name || 'SEC EDGAR Official API'}
        subtitle={edgarConnector?.description || 'Configured via SecureMCPGateway'}
        badge={
          <Badge variant={edgarConnector?.enabled ? 'emerald' : 'amber'} size="xs">
            {edgarConnector?.enabled ? 'Enabled (Read-Only)' : loading ? 'Checking' : 'Disabled'}
          </Badge>
        }
      >
        <div className="flex flex-col gap-4">
          <div className="flex flex-wrap gap-2">
            {(edgarConnector?.allowed_tools || ['sec_lookup_cik', 'sec_recent_filings']).map((tool) => (
              <span
                key={tool}
                className="px-2.5 py-1 rounded-md bg-obsidian-surface-2 border border-obsidian-border-subtle text-xs font-mono text-obsidian-text flex items-center gap-1.5"
              >
                <ShieldCheck className="w-3.5 h-3.5 text-obsidian-success" />
                {tool}
              </span>
            ))}
          </div>

          <div className="pt-3 border-t border-obsidian-border-subtle flex flex-col sm:flex-row items-stretch sm:items-center gap-2.5">
            <input
              type="text"
              value={tickerQuery}
              onChange={(e) => setTickerQuery(e.target.value.toUpperCase())}
              placeholder="Ticker symbol (e.g. AAPL, MSFT)"
              className="rounded-lg bg-obsidian-bg border border-obsidian-border px-3 py-2 text-xs font-mono text-obsidian-text focus:outline-none sm:w-56"
            />
            {onLaunchResearch && (
              <Button
                variant="primary"
                size="sm"
                onClick={() =>
                  onLaunchResearch(
                    `Look up SEC EDGAR CIK and recent 10-K/10-Q filings for ${tickerQuery || 'AAPL'} and verify key financial figures.`
                  )
                }
                icon={<FlaskConical className="w-3.5 h-3.5" />}
              >
                Run SEC Research in Studio
              </Button>
            )}
          </div>
        </div>
      </Card>
    </div>
  );
};
