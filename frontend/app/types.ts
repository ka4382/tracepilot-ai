export type Evidence = {
  id: string;
  service: string;
  kind: string;
  text: string;
  source: string;
  request_id?: string | null;
  at: string;
};
export type Case = { id: string; title: string; service: string };
export type Hypothesis = {
  cause: string;
  supporting: string[];
  contradicting: string[];
  summary: string;
};
export type Report = {
  diagnosis?: string;
  executive_summary?: string;
  recommendation?: string;
  uncertainty?: string;
  citations?: string[];
  contradictions?: string[];
  check?: string;
  preventive_measures?: string;
};
export type Run = {
  id: string;
  status: string;
  created: string;
  version: number;
  state: {
    description: string;
    service: string;
    mode: string;
    model: string;
    phase: string;
    severity?: string;
    updated?: string;
    evidence: Evidence[];
    hypotheses: Hypothesis[];
    usage: { tokens: number; calls: number; retries: number };
    history: { tool: string; duration_ms: number; records: number }[];
    report: Report;
    review: string;
    verification: {
      passed?: boolean;
      before?: number;
      after?: number;
      expected?: number;
    };
  };
};
export type EventRow = {
  seq: number;
  step: string;
  detail: string;
  at: string;
};
export type Summary = {
  systems: {
    system: string;
    top1: number;
    p95_ms: number;
    citation_precision: number | null;
    mean_calls: number;
    estimated_cost: number | null;
  }[];
  mode?: string;
  split?: string;
  cases?: number;
  retrieval?: { mrr: number; recall_at_3: number };
  timestamp?: string;
};
export type Config = {
  provider: string;
  model: string;
  mode: string;
  tools: string;
  database: string;
  queue: string;
};
