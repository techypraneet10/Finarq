import React, { useState, useEffect } from 'react';
import {
  Plug,
  ShieldCheck,
  RefreshCw,
  AlertTriangle,
  Power,
  Activity,
} from 'lucide-react';
import { api } from '../../api/client';
import { Card } from '../../design-system/Card';
import { Button } from '../../design-system/Button';
import { Badge } from '../../design-system/Badge';

interface ConnectorItem {
  connector_id: string;
  name: string;
  description: string;
  enabled: boolean;
  read_only: boolean;
  allowed_tools: string[];
}

export const DataSourcesView: React.FC = () => {
  const [connectors, setConnectors] = useState<ConnectorItem[]>([]);
  const [auditEntries, setAuditEntries] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [togglingId, setTogglingId] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const loadData = async () => {
    setLoading(true);
    setError(null);
    try {
      const [connRes, auditRes] = await Promise.all([
        api.listConnectors(),
        api.getConnectorAudit().catch(() => ({ entries: [] })),
      ]);
      setConnectors(connRes.connectors || []);
      setAuditEntries(auditRes.entries || auditRes.audit || []);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load MCP connectors.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const handleToggle = async (connector: ConnectorItem) => {
    setTogglingId(connector.connector_id);
    setError(null);
    try {
      if (connector.enabled) {
        await api.disableConnector(connector.connector_id);
      } else {
        await api.enableConnector(connector.connector_id);
      }
      await loadData();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to update connector state.');
    } finally {
      setTogglingId(null);
    }
  };

  const enabledCount = connectors.filter((c) => c.enabled).length;

  return (
    <div className="flex flex-col gap-5 animate-fade-in" data-testid="mcp-connectors-view">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <div className="flex items-center gap-2.5">
            <h1 className="text-xl font-semibold text-obsidian-text tracking-tight flex items-center gap-2">
              <Plug className="w-5 h-5 text-obsidian-text-secondary" />
              MCP Connectors
            </h1>
            <Badge variant="outline" size="xs">
              {enabledCount} / {connectors.length} Enabled
            </Badge>
          </div>
          <p className="text-xs text-obsidian-text-secondary mt-0.5">
            Tenant-scoped Model Context Protocol connectors managed through SecureMCPGateway.
          </p>
        </div>
        <Button
          variant="outline"
          size="sm"
          onClick={loadData}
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

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        {connectors.map((conn) => (
          <Card
            key={conn.connector_id}
            title={conn.name}
            subtitle={conn.description}
            badge={
              <Badge variant={conn.enabled ? 'emerald' : 'slate'} size="xs">
                {conn.enabled ? 'Enabled' : 'Disabled'}
              </Badge>
            }
            actions={
              <Button
                variant={conn.enabled ? 'outline' : 'primary'}
                size="xs"
                loading={togglingId === conn.connector_id}
                onClick={() => handleToggle(conn)}
                icon={<Power className="w-3 h-3" />}
              >
                {conn.enabled ? 'Disable' : 'Enable'}
              </Button>
            }
          >
            <div className="flex flex-col gap-3 text-xs">
              <div className="flex items-center justify-between text-obsidian-text-secondary">
                <span>Connector ID: <code className="font-mono text-obsidian-text">{conn.connector_id}</code></span>
                <Badge variant="outline" size="xs">
                  {conn.read_only ? 'Read-Only' : 'Read/Write'}
                </Badge>
              </div>
              <div className="flex flex-wrap gap-1.5">
                {conn.allowed_tools.map((tool) => (
                  <span
                    key={tool}
                    className="px-2 py-0.5 rounded bg-obsidian-surface-2 border border-obsidian-border-subtle font-mono text-[11px] text-obsidian-text flex items-center gap-1"
                  >
                    <ShieldCheck className="w-3 h-3 text-obsidian-success" />
                    {tool}
                  </span>
                ))}
              </div>
            </div>
          </Card>
        ))}
      </div>

      <Card
        title="Gateway Audit Trail"
        subtitle="Recent MCP tool invocations and policy checks"
        actions={<Activity className="w-4 h-4 text-obsidian-muted" />}
      >
        {auditEntries.length > 0 ? (
          <div className="flex flex-col gap-1.5">
            {auditEntries.slice(0, 10).map((entry: any, i: number) => (
              <div
                key={i}
                className="p-2.5 rounded-lg bg-obsidian-surface-2 border border-obsidian-border-subtle text-xs font-mono text-obsidian-text-secondary flex items-center justify-between"
              >
                <span>{entry.tool_name || entry.connector_id || 'mcp_event'}</span>
                <span className="text-obsidian-muted">{entry.status || 'recorded'}</span>
              </div>
            ))}
          </div>
        ) : (
          <p className="text-xs text-obsidian-muted">
            No MCP connector audit events recorded in this session yet.
          </p>
        )}
      </Card>
    </div>
  );
};
