"use client";
import { useCallback, useEffect, useState } from "react";
import type { Case, Config, EventRow, Run, Summary } from "./types";
type View =
  | "Overview"
  | "New incident"
  | "Investigation"
  | "Report"
  | "History"
  | "Evaluation"
  | "Settings";
const navigation: View[] = [
  "Overview",
  "New incident",
  "Investigation",
  "Report",
  "History",
  "Evaluation",
  "Settings",
];
const symbols = ["▦", "＋", "⌘", "▤", "◷", "▥", "⚙"];
const fmt = (s: string) => s.replaceAll("_", " ");
const time = (s: string) =>
  new Date(s).toLocaleTimeString([], {
    hour: "2-digit",
    minute: "2-digit",
    second: "2-digit",
  });
async function api<T>(path: string, body?: object): Promise<T> {
  const response = await fetch(
    "/api/" + path,
    body
      ? {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(body),
        }
      : { cache: "no-store" },
  );
  if (!response.ok) {
    const e = await response.json().catch(() => ({}));
    throw Error(
      typeof e.detail === "string"
        ? e.detail
        : "Request failed (" + response.status + ")",
    );
  }
  return response.json();
}
function Badge({ value }: { value: string }) {
  return (
    <span className={"badge " + value}>
      <i />
      {fmt(value)}
    </span>
  );
}
function Empty({ children }: { children: React.ReactNode }) {
  return <p className="empty">{children}</p>;
}
export default function Console() {
  const [view, setView] = useState<View>("Overview"),
    [runs, setRuns] = useState<Run[]>([]),
    [cases, setCases] = useState<Case[]>([]),
    [cfg, setCfg] = useState<Config>(),
    [bench, setBench] = useState<Summary>({ systems: [] }),
    [counts, setCounts] = useState({
      incidents: 0,
      diagnoses: {} as Record<string, number>,
      statuses: {} as Record<string, number>,
    });
  const [run, setRun] = useState<Run>(),
    [events, setEvents] = useState<EventRow[]>([]),
    [err, setErr] = useState(""),
    [busy, setBusy] = useState(false),
    [ready, setReady] = useState(false),
    [light, setLight] = useState(false),
    [menu, setMenu] = useState(false);
  const [description, setDescription] = useState(""),
    [service, setService] = useState("booking"),
    [scenario, setScenario] = useState("TF-001"),
    [budget, setBudget] = useState(6),
    [logs, setLogs] = useState<string[]>([]),
    [filter, setFilter] = useState(""),
    [evidenceId, setEvidenceId] = useState(""),
    [offset, setOffset] = useState(0);
  const load = useCallback(async () => {
    const [r, c, s, b, o] = await Promise.all([
      api<Run[]>("investigations?limit=20&offset=" + offset),
      api<Case[]>("scenarios"),
      api<Config>("settings"),
      api<Summary>("benchmarks"),
      api<typeof counts>("overview"),
    ]);
    setRuns(r);
    setCases(c);
    setCfg(s);
    setBench(b);
    setCounts(o);
    setReady(true);
  }, [offset]);
  useEffect(() => {
    load().catch((e) => setErr(e.message));
  }, [load]);
  useEffect(() => {
    setLight(localStorage.getItem("appearance") === "light");
  }, []);
  const key = run?.id;
  useEffect(() => {
    if (!key) return;
    let closed = false;
    let es: EventSource | undefined;
    const sync = async () => {
      const [r, t] = await Promise.all([
        api<Run>("investigations/" + key),
        api<EventRow[]>("investigations/" + key + "/timeline"),
      ]);
      if (closed) return;
      setRun(r);
      setEvents(t);
      if (!["queued", "running"].includes(r.status)) {
        es?.close();
        await load();
      }
    };
    es = new EventSource("/api/investigations/" + key + "/events");
    let pending: ReturnType<typeof setTimeout> | undefined;
    const refresh = () => {
      if (pending || closed) return;
      pending = setTimeout(() => {
        sync()
          .catch((e) => setErr(e.message))
          .finally(() => {
            pending = undefined;
          });
      }, 80);
    };
    es.onmessage = refresh;
    es.onerror = refresh;
    sync().catch((e) => setErr(e.message));
    return () => {
      closed = true;
      clearTimeout(pending);
      es?.close();
    };
  }, [key, load, run?.status]);
  function go(v: View) {
    setView(v);
    setMenu(false);
    setErr("");
  }
  async function act(fn: () => Promise<void>) {
    if (busy) return;
    setBusy(true);
    setErr("");
    try {
      await fn();
    } catch (e) {
      setErr((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  async function start(sample?: string) {
    await act(async () => {
      const i = await api<{ id: string }>(
        "incidents",
        sample
          ? { scenario: sample }
          : { description, service, scenario: scenario || null, budget, logs },
      );
      const r = await api<Run>("incidents/" + i.id + "/investigate", {});
      setEvents([]);
      setEvidenceId("");
      setRun(r);
      go("Investigation");
      await load();
    });
  }
  function open(r: Run, v: View = "Investigation") {
    setEvidenceId("");
    setRun(r);
    go(v);
  }
  async function action(name: string, data: object = {}) {
    if (!run) return;
    await act(async () => {
      const r = await api<Run>("investigations/" + run.id + "/" + name, data);
      setRun(r);
      await load();
    });
  }
  const total = Object.values(counts.statuses).reduce((a, b) => a + b, 0),
    active = (counts.statuses.running || 0) + (counts.statuses.queued || 0),
    review = counts.statuses.awaiting_review || 0;
  const selected = run?.state.evidence.find((e) => e.id === evidenceId);
  const duration = run
    ? Math.max(
        0,
        (Date.parse(run.state.updated || run.created) -
          Date.parse(run.created)) /
          1000,
      ).toFixed(2)
    : "0";
  const titles: Record<View, string> = {
    Overview: "Operations overview",
    "New incident": "Create incident",
    Investigation: "Investigation workspace",
    Report: "Root cause report",
    History: "Investigation history",
    Evaluation: "Evaluation results",
    Settings: "Workspace settings",
  };
  function table(rows: Run[]) {
    return rows.length ? (
      <div className="tableScroll">
        <table>
          <thead>
            <tr>
              <th>Investigation</th>
              <th>Service</th>
              <th>Status</th>
              <th>Started</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((r) => (
              <tr key={r.id}>
                <td>
                  <button className="link" onClick={() => open(r)}>
                    {r.state.description}
                  </button>
                  <small>{r.id.slice(0, 8)}</small>
                </td>
                <td>{r.state.service}</td>
                <td>
                  <Badge value={r.status} />
                </td>
                <td className="mono">{time(r.created)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    ) : (
      <Empty>
        Investigations appear here after you start a sample or create an
        incident.
      </Empty>
    );
  }
  function citations(ids: string[] = []) {
    return ids.map((id) => (
      <button
        className="chip"
        key={id}
        onClick={() => {
          setEvidenceId(id);
          go("Investigation");
        }}
      >
        {id}
      </button>
    ));
  }
  return (
    <div className={"shell " + (light ? "light" : "")}>
      <aside className={menu ? "open" : ""}>
        <div className="brand">
          <b className="mark">ϟ</b>TracePilot <span>AI</span>
        </div>
        <div className="tenant">
          <i />
          TicketFlow workspace
        </div>
        <nav aria-label="Workspace navigation">
          {navigation.map((v, i) => (
            <button
              key={v}
              className={view === v ? "chosen" : ""}
              onClick={() => go(v)}
            >
              <span>{symbols[i]}</span>
              {v}
            </button>
          ))}
        </nav>
        <div className="sidefoot">
          <i /> Local workspace
        </div>
      </aside>
      <main>
        <header>
          <button
            className="mobile"
            onClick={() => setMenu(!menu)}
            aria-label="Toggle navigation"
          >
            ☰
          </button>
          <span>
            Workspace <em>/</em> {view}
          </span>
          <div>
            <span className="mode">
              {cfg ? `${cfg.mode} · ${cfg.provider}/${cfg.model || "unset"}` : "Connecting"}
            </span>
            <button
              className="theme"
              aria-label="Toggle theme"
              onClick={() => {
                localStorage.setItem("appearance", light ? "dark" : "light");
                setLight(!light);
              }}
            >
              {light ? "☾" : "☀"}
            </button>
          </div>
        </header>
        <article>
          {err && (
            <div role="alert" className="error">
              {err} <button onClick={() => act(load)}>Retry connection</button>
            </div>
          )}
          <section className="heading">
            <div>
              <div className="sectionLabel">
                <i />
                {view === "Evaluation"
                  ? "BENCHMARK LAB"
                  : "INCIDENT OPERATIONS"}
              </div>
              <h1>{titles[view]}</h1>
            </div>
            {view === "Overview" && (
              <button
                className="primary"
                disabled={busy || !ready}
                onClick={() => start("TF-001")}
              >
                ▷ &nbsp; Investigate sample
              </button>
            )}
          </section>
          {!ready && !err && <Empty>Connecting to the local workspace…</Empty>}
          {view === "Overview" && (
            <>
              <div className="stats">
                {[
                  ["Total incidents", counts.incidents],
                  ["Investigations", total],
                  ["In progress", active],
                  ["Awaiting review", review],
                ].map(([name, v]) => (
                  <div className="stat" key={name}>
                    <span>{name}</span>
                    <strong>{ready ? v : "—"}</strong>
                  </div>
                ))}
              </div>
              <div className="grid">
                <section className="panel wide">
                  <div className="panelhead">
                    <h2>Recent investigations</h2>
                    <button className="link" onClick={() => go("History")}>
                      View history →
                    </button>
                  </div>
                  {table(runs.slice(0, 5))}
                </section>
                <section className="panel">
                  <div className="panelhead">
                    <h2>Investigation status</h2>
                  </div>
                  {Object.entries(counts.statuses).length ? (
                    Object.entries(counts.statuses).map(([s, v]) => (
                      <div className="barrow" key={s}>
                        <label>
                          {fmt(s)} <b>{v}</b>
                        </label>
                        <progress value={v} max={total} />
                      </div>
                    ))
                  ) : (
                    <Empty>No recorded runs yet.</Empty>
                  )}
                  {Object.keys(counts.diagnoses).length > 0 && (
                    <>
                      <h3>Reported causes</h3>
                      {Object.entries(counts.diagnoses).map(
                        ([label, count]) => (
                          <div className="barrow" key={label}>
                            <label>
                              {fmt(label)} <b>{count}</b>
                            </label>
                            <progress value={count} max={total} />
                          </div>
                        ),
                      )}
                    </>
                  )}
                </section>
              </div>
              <section className="panel">
                <div className="panelhead">
                  <h2>Scenario library</h2>
                  <span>{cases.length} fixtures</span>
                </div>
                <div className="samples">
                  {cases
                    .filter((c) => ["TF-001", "TF-003", "TF-063"].includes(c.id))
                    .map((c) => (
                      <button
                        key={c.id}
                        onClick={() => start(c.id)}
                        disabled={busy}
                      >
                        <small>
                          {c.id} · {c.service}
                        </small>
                        <strong>{c.title}</strong>
                        <span>Investigate →</span>
                      </button>
                    ))}
                </div>
              </section>
            </>
          )}
          {view === "New incident" && (
            <form
              className="panel form"
              onSubmit={(e) => {
                e.preventDefault();
                start();
              }}
            >
              <label>
                Sample scenario
                <select
                  value={scenario}
                  onChange={(e) => setScenario(e.target.value)}
                >
                  <option value="">Custom incident</option>
                  {cases.map((c) => (
                    <option key={c.id} value={c.id}>
                      {c.id} · {c.title}
                    </option>
                  ))}
                </select>
              </label>
              <label>
                Description
                <textarea
                  placeholder="Describe the symptoms you observed"
                  value={description}
                  required={!scenario}
                  maxLength={2000}
                  onChange={(e) => setDescription(e.target.value)}
                />
              </label>
              <div className="two">
                <label>
                  Service
                  <select
                    disabled={!!scenario}
                    value={
                      scenario
                        ? cases.find((c) => c.id === scenario)?.service ||
                          service
                        : service
                    }
                    onChange={(e) => setService(e.target.value)}
                  >
                    {[
                      "booking",
                      "payment",
                      "worker",
                      "gateway",
                      "inventory",
                      "notifications",
                    ].map((s) => (
                      <option key={s}>{s}</option>
                    ))}
                  </select>
                </label>
                <label>
                  Tool call budget
                  <input
                    type="number"
                    min="1"
                    max="9"
                    required
                    value={budget}
                    onChange={(e) => setBudget(Number(e.target.value))}
                  />
                </label>
              </div>
              <label>
                Synthetic log file · .txt or .log, up to 64 KiB
                <input
                  type="file"
                  accept=".txt,.log"
                  onChange={async (e) => {
                    const file = e.target.files?.[0];
                    setLogs([]);
                    if (!file) return;
                    if (
                      file.size > 65536 ||
                      !/[.](txt|log)$/i.test(file.name)
                    ) {
                      setErr("Select a .txt or .log file up to 64 KiB.");
                      e.target.value = "";
                      return;
                    }
                    setLogs((await file.text()).split(/\r?\n/).filter(Boolean));
                    setErr("");
                  }}
                />
              </label>
              <button className="primary" disabled={busy}>
                Start investigation
              </button>
            </form>
          )}
          {(view === "Investigation" || view === "Report") && !run && (
            <section className="panel">
              <Empty>
                Select an investigation from history or start a sample.
              </Empty>
              <button onClick={() => go("History")}>Open history</button>
            </section>
          )}
          {run && (view === "Investigation" || view === "Report") && (
            <>
              <section className="panel incident">
                <div>
                  <Badge value={run.status} />
                  <small>
                    {run.id.slice(0, 8)} · {run.state.service} ·{" "}
                    {run.state.mode} · {run.state.provider || "demo"}/
                    {run.state.model || "unset"}
                  </small>
                  <h2>{run.state.description}</h2>
                </div>
                <div className="actions">
                  {view === "Investigation" && run.state.report.diagnosis && (
                    <button onClick={() => go("Report")}>Open report →</button>
                  )}
                  {["running", "queued"].includes(run.status) && (
                    <button onClick={() => action("cancel")}>Cancel</button>
                  )}
                  {["failed", "cancelled"].includes(run.status) && (
                    <button onClick={() => action("resume")}>Resume</button>
                  )}
                  {view === "Report" && run.state.report.diagnosis && (
                    <a
                      className="button"
                      href={"/api/investigations/" + run.id + "/export"}
                      download
                    >
                      Export JSON ↓
                    </a>
                  )}
                </div>
              </section>
              {view === "Investigation" ? (
                <>
                  <div className="stats">
                    {[
                      ["Current step", run.state.phase],
                      ["Elapsed", duration + " s"],
                      ["Tool calls", run.state.history.length],
                      [
                        "Tokens",
                        run.state.usage.input_tokens || run.state.usage.output_tokens
                          ? `${run.state.usage.tokens} (${run.state.usage.input_tokens || 0} in / ${run.state.usage.output_tokens || 0} out)`
                          : run.state.usage.tokens,
                      ],
                    ].map(([k, v]) => (
                      <div className="stat" key={String(k)}>
                        <span>{k}</span>
                        <strong>{v}</strong>
                      </div>
                    ))}
                  </div>
                  {run.state.plan?.rationale && (
                    <section className="panel">
                      <small>Latest planner rationale</small>
                      <p>{run.state.plan.rationale}</p>
                    </section>
                  )}
                  <div className="grid">
                    <section className="panel">
                      <h2>Execution timeline</h2>
                      <ol className="timeline">
                        {events.map((e) => (
                          <li key={e.seq}>
                            <small>
                              {time(e.at)} · {e.step}
                            </small>
                            <p>{e.detail}</p>
                          </li>
                        ))}
                      </ol>
                    </section>
                    <section className="panel">
                      <h2>Evidence inspector</h2>
                      {run.state.history.length > 0 && (
                        <details>
                          <summary>Tool call statistics</summary>
                          <table>
                            <thead>
                              <tr>
                                <th>Tool</th>
                                <th>Records</th>
                                <th>Status</th>
                                <th>Duration</th>
                              </tr>
                            </thead>
                            <tbody>
                              {run.state.history.map((h, idx) => (
                                <tr key={`${idx}-${h.tool}`}>
                                  <td>{fmt(h.tool)}</td>
                                  <td>{h.records}</td>
                                  <td>{h.success === false ? "failed" : "ok"}</td>
                                  <td>{h.duration_ms.toFixed(2)} ms</td>
                                </tr>
                              ))}
                            </tbody>
                          </table>
                        </details>
                      )}
                      {run.state.evidence.length === 0 && (
                        <Empty>Waiting for observations.</Empty>
                      )}
                      {run.state.evidence.map((e) => (
                        <details
                          key={e.id}
                          open={selected?.id === e.id || undefined}
                        >
                          <summary>
                            <span className="kind">{e.kind}</span> {e.source}
                          </summary>
                          <code>{e.text}</code>
                          {e.request_id && (
                            <small>Request {e.request_id}</small>
                          )}
                          <small>
                            {e.id} · {e.at}
                          </small>
                        </details>
                      ))}
                      <h3>Ranked hypotheses</h3>
                      {run.state.hypotheses.map((h) => (
                        <p key={h.cause}>
                          {fmt(h.cause)} {citations(h.supporting)}
                        </p>
                      ))}
                      {!run.state.hypotheses.length && (
                        <Empty>No supported hypothesis yet.</Empty>
                      )}
                    </section>
                  </div>
                </>
              ) : (
                <section className="panel report">
                  <h2>
                    {fmt(run.state.report.diagnosis || "Pending investigation")}
                  </h2>
                  <p>{run.state.report.executive_summary}</p>
                  <h3>Supporting evidence</h3>
                  {run.state.report.citations?.length ? (
                    citations(run.state.report.citations)
                  ) : (
                    <p>None cited.</p>
                  )}
                  <h3>Contradictory evidence</h3>
                  {run.state.report.contradictions?.length ? (
                    citations(run.state.report.contradictions)
                  ) : (
                    <p>None recorded.</p>
                  )}
                  <h3>Alternative explanations</h3>
                  {run.state.hypotheses.slice(1).map((h) => (
                    <p key={h.cause}>
                      {fmt(h.cause)} · {h.summary}
                    </p>
                  ))}
                  {run.state.hypotheses.length < 2 && (
                    <p>No additional hypothesis met the evidence threshold.</p>
                  )}
                  <h3>Recommendation</h3>
                  <p>{run.state.report.recommendation}</p>
                  {run.state.report.preventive_measures && (
                    <p>{run.state.report.preventive_measures}</p>
                  )}
                  <p>{run.state.report.uncertainty}</p>
                  <small>
                    Generated in {run.state.mode} using {run.state.provider || "demo"}/
                    {run.state.model || "unset"}
                  </small>
                  <h3>Human review</h3>
                  <p>
                    {fmt(run.state.review)}{" "}
                    {run.state.report.check &&
                      "· Isolated check: " + fmt(run.state.report.check)}
                  </p>
                  {run.status === "awaiting_review" && (
                    <div className="actions">
                      <button
                        className="primary"
                        disabled={busy}
                        onClick={() =>
                          action("review", { decision: "approved" })
                        }
                      >
                        Approve recommendation
                      </button>
                      <button
                        disabled={busy}
                        onClick={() =>
                          action("review", { decision: "rejected" })
                        }
                      >
                        Reject
                      </button>
                    </div>
                  )}
                  {run.state.verification.passed !== undefined && (
                    <p>
                      Verification{" "}
                      {run.state.verification.passed ? "passed" : "failed"} ·
                      Before {run.state.verification.before} · After{" "}
                      {run.state.verification.after} · Expected{" "}
                      {run.state.verification.expected}
                    </p>
                  )}
                </section>
              )}
            </>
          )}
          {view === "History" && (
            <section className="panel">
              <div className="panelhead">
                <h2>All investigations</h2>
                <input
                  aria-label="Filter this page"
                  placeholder="Filter this page…"
                  value={filter}
                  onChange={(e) => setFilter(e.target.value)}
                />
              </div>
              {table(
                runs.filter((r) =>
                  (r.state.description + " " + r.status)
                    .toLowerCase()
                    .includes(filter.toLowerCase()),
                ),
              )}
              <div className="actions">
                <button
                  disabled={offset === 0}
                  onClick={() => setOffset(Math.max(0, offset - 20))}
                >
                  Previous
                </button>
                <button
                  disabled={runs.length < 20}
                  onClick={() => setOffset(offset + 20)}
                >
                  Next
                </button>
              </div>
            </section>
          )}
          {view === "Evaluation" && (
            <>
              {!bench.live && (
                <section className="panel">
                  <div className="panelhead">
                    <h2>Live model evaluation</h2>
                    <span>PENDING AUTHORIZATION</span>
                  </div>
                  <p>
                    No live LLM evaluation is archived yet. Configure{" "}
                    <code>TRACEPILOT_PROVIDER</code>, <code>TRACEPILOT_MODEL</code>,
                    and an API key (or local Ollama model), then run{" "}
                    <code>python -m benchmarks.evaluate --live --suite all</code>{" "}
                    to compare Single pass, RAG, and Agent on real model calls.
                  </p>
                </section>
              )}
              {(
                [
                  ["Live model comparison", bench.live],
                  ["Deterministic test-double comparison", bench.deterministic || bench],
                ] as const
              )
                .filter(([, suite]) => suite && suite.systems.length > 0)
                .map(([heading, suite]) => (
                  <section className="panel" key={heading}>
                    <div className="panelhead">
                      <h2>{heading}</h2>
                      <span>
                        {suite!.mode} · {suite!.model || "ticketflow-rules-v1"}
                      </span>
                    </div>
                    <p>
                      {suite!.cases} cases · {suite!.split} split ·{" "}
                      {suite!.suite || "all"} suite · {suite!.timestamp}
                    </p>
                    <div className="tableScroll">
                      <table>
                        <thead>
                          <tr>
                            {[
                              "System",
                              "Top-1",
                              "Macro F1",
                              "P95 latency",
                              "Citation precision",
                              "Citation recall",
                              "Abstention",
                              "Calls / case",
                              "Tokens",
                            ].map((s) => (
                              <th key={s}>{s}</th>
                            ))}
                          </tr>
                        </thead>
                        <tbody>
                          {suite!.systems.map((b) => (
                            <tr key={b.system}>
                              <td>{b.system}</td>
                              <td>{(100 * b.top1).toFixed(1)}%</td>
                              <td>{b.macro_f1 !== undefined ? b.macro_f1.toFixed(3) : "—"}</td>
                              <td>{b.p95_ms.toFixed(1)} ms</td>
                              <td>{b.citation_precision?.toFixed(2) ?? "—"}</td>
                              <td>{b.citation_recall?.toFixed(2) ?? "—"}</td>
                              <td>{b.correct_abstention?.toFixed(2) ?? "—"}</td>
                              <td>{b.mean_calls.toFixed(1)}</td>
                              <td>{b.tokens ?? 0}</td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                    {suite!.systems.map((s) => (
                      <div className="barrow" key={s.system}>
                        <label>
                          {s.system} · Top-1 accuracy ({(s.top1 * 100).toFixed(1)}%)
                        </label>
                        <progress value={s.top1} max={1} />
                        <label>{s.system} · P95 latency</label>
                        <progress
                          value={s.p95_ms}
                          max={Math.max(...suite!.systems.map((x) => x.p95_ms)) || 1}
                        />
                      </div>
                    ))}
                    <p>
                      Retrieval MRR {suite!.retrieval?.mrr.toFixed(3)} · Recall@3{" "}
                      {suite!.retrieval?.recall_at_3.toFixed(3)}
                    </p>
                  </section>
                ))}
              {!bench.systems.length && !bench.live && !bench.deterministic && (
                <section className="panel">
                  <Empty>
                    Run the benchmark to inspect measured comparisons.
                  </Empty>
                </section>
              )}
            </>
          )}
          {view === "Settings" && (
            <section className="panel">
              <h2>Provider and runtime</h2>
              <dl>
                {Object.entries(cfg || {}).map(([k, v]) => (
                  <div key={k}>
                    <dt>{fmt(k)}</dt>
                    <dd>{String(v)}</dd>
                  </div>
                ))}
              </dl>
              <p>
                Configure provider and model through the project environment,
                then restart the API.
              </p>
              <a className="button" href="/docs">
                Interactive API documentation ↗
              </a>
            </section>
          )}
        </article>
      </main>
    </div>
  );
}
