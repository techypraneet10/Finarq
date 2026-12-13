import { describe, expect, it } from 'vitest';
import { api } from '../api/client';

describe('Phase 5 Release API Client Surface', () => {
  it('exposes Phase 1-4 multimodal, research, connector, and LLMOps client methods', () => {
    expect(typeof api.getDocumentRegions).toBe('function');
    expect(typeof api.getDocumentPageImageUrl).toBe('function');
    expect(typeof api.createResearchSession).toBe('function');
    expect(typeof api.getResearchSession).toBe('function');
    expect(typeof api.cancelResearchSession).toBe('function');
    expect(typeof api.listConnectors).toBe('function');
    expect(typeof api.enableConnector).toBe('function');
    expect(typeof api.disableConnector).toBe('function');
    expect(typeof api.listLlmopsModels).toBe('function');
    expect(typeof api.listPrompts).toBe('function');
    expect(typeof api.getUsageSummary).toBe('function');
  });
});
