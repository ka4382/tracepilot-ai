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
  confidence?: string;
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
  provider?: string;
  model?: string;
  mode?: string;
  severity?: string;
  category?: string;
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
    provider?: string;
    model: string;
    phase: string;
    severity?: string;
    updated?: string;
    plan?: { tool?: string; query?: string; rationale?: string; insufficient_evidence?: boolean };
    evidence: Evidence[];
    hypotheses: Hypothesis[];
    usage: {
      tokens: number;
      input_tokens?: number;
      output_tokens?: number;
      calls: number;
      retries: number;
    };
    history: { tool: string; duration_ms: number; records: number; success?: boolean }[];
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
export type SystemMetric = {
  system: string;
  top1: number;
  macro_f1?: number;
  p95_ms: number;
  citation_precision: number | null;
  citation_recall?: number | null;
  correct_abstention?: number | null;
  false_diagnosis?: number;
  mean_calls: number;
  tokens?: number;
  estimated_cost: number | null;
};
export type SuiteSummary = {
  systems: SystemMetric[];
  mode?: string;
  model?: string;
  provider?: string;
  suite?: string;
  split?: string;
  cases?: number;
  retrieval?: { mrr: number; recall_at_3: number };
  timestamp?: string;
};
export type Summary = SuiteSummary & {
  live?: SuiteSummary | null;
  deterministic?: SuiteSummary | null;
};
export type Config = {
  provider: string;
  model: string;
  mode: string;
  live_ready?: boolean;
  tools: string;
  database: string;
  queue: string;
};
