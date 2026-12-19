import { useEffect, useState, type FormEvent } from "react";

type Agent = { agent_id?: string; name?: string; description?: string; status?: string };
type Health = { status: string; service?: string };
const API = import.meta.env.VITE_BUMBLE_API ?? "";

export default function App() {
  const [health, setHealth] = useState<Health | null>(null);
  const [agents, setAgents] = useState<Agent[]>([]);
  const [task, setTask] = useState("");
  const [runs, setRuns] = useState<Array<{id:string;status:string;summary?:string}>>([]);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);\n  const [distributed, setDistributed] = useState(false);

  async function refresh() {
    try {
      const [h, a] = await Promise.all([fetch(API + "/health"), fetch(API + "/v1/agents")]);
      if (!h.ok || !a.ok) throw new Error("API request failed");
      setHealth(await h.json()); setAgents(await a.json()); setError("");
    } catch (e) { setError(e instanceof Error ? e.message : "Connection failed"); }
  }
  useEffect(() => { void refresh(); const timer = window.setInterval(() => void refresh(), 10000); return () => window.clearInterval(timer); }, []);

  async function submit(e: FormEvent) {
    e.preventDefault(); if (!task.trim()) return;
    setBusy(true); setError("");
    try {
      const response = await fetch(API + (distributed ? "/v1/dispatch" : "/v1/runs"), {method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({task})});
      if (!response.ok) throw new Error(await response.text());
      const data = await response.json();
      setRuns(current => [{id:data.trace_id ?? data.task_id ?? data.message_id ?? "submitted",status:data.status,summary:data.summary ?? (distributed ? "Queued for Redis worker pool" : "Completed locally")}, ...current]);
      setTask("");
    } catch (e) { setError(e instanceof Error ? e.message : "Run submission failed"); }
    finally { setBusy(false); }
  }

  useEffect(() => {
    const pending = runs.filter(run => run.status === "queued" || run.status === "running");
    if (!pending.length) return;
    let cancelled = false;
    const poll = async () => {
      const updates = await Promise.all(pending.map(async run => {
        try {
          const response = await fetch(API + "/v1/dispatch/" + encodeURIComponent(run.id));
          return response.ok ? {id: run.id, data: await response.json()} : null;
        } catch { return null; }
      }));
      if (cancelled) return;
      setRuns(current => current.map(run => {
        const update = updates.find(item => item?.id === run.id);
        return update?.data ? {...run, status: update.data.status, summary: update.data.summary ?? update.data.error ?? run.summary} : run;
      }));
    };
    void poll();
    const timer = window.setInterval(() => void poll(), 4000);
    return () => { cancelled = true; window.clearInterval(timer); };
  }, [runs]);

  return <main className="shell">
    <header><div className="brand"><span className="mark">B</span><div><b>BUMBLE</b><small>AGENTIC SYSTEMS / CONTROL PLANE</small></div></div><div className="top-meta"><span className="pulse"/> LIVE TELEMETRY <span className="version">B1 / FOUNDATION</span></div></header>
    <section className="hero"><div><p className="eyebrow">OPERATIONS OVERVIEW / 001</p><h1>Command the<br/><em>collective.</em></h1><p className="lede">A clear view into orchestration, worker capacity and execution flow.</p></div><div className="health-card"><span className="eyebrow">CONTROL PLANE</span><strong>{health?.status?.toUpperCase() ?? "CONNECTING"}</strong><small>{health?.service ?? "BUMBLE API"}</small><span className={health?.status === "ok" ? "status-dot" : "status-dot muted"}/></div></section>
    {error && <div className="error">{error} — verify the Bumble API is running at localhost:8000.</div>}
    <section className="metrics"><article><span>REGISTERED AGENTS</span><b>{agents.length.toString().padStart(2,"0")}</b><small>discovered from runtime</small></article><article><span>RECENT SUBMISSIONS</span><b>{runs.length.toString().padStart(2,"0")}</b><small>this console session</small></article><article><span>TRANSPORT</span><b>REST</b><small>gRPC optional adapter</small></article><article><span>MEMORY LAYER</span><b>SQL / VECTOR</b><small>adapter availability varies</small></article></section>
    <section className="workspace"><div className="panel agents"><div className="panel-head"><div><span className="eyebrow">01 / RUNTIME</span><h2>Agent registry</h2></div><span className="count">{agents.length} NODES</span></div>{agents.length ? agents.map((agent,i)=><div className="agent-row" key={agent.agent_id ?? agent.name ?? i}><span className="agent-index">{String(i+1).padStart(2,"0")}</span><div><b>{agent.agent_id ?? agent.name ?? "Registered agent"}</b><small>{agent.description ?? "Execution worker"}</small></div><span className="tag">{agent.status ?? "READY"}</span></div>) : <p className="empty">No agents returned yet. Check API connectivity.</p>}</div>
    <div className="panel launch"><div className="panel-head"><div><span className="eyebrow">02 / DISPATCH</span><h2>New execution</h2></div><span className="spark">✳</span></div><form onSubmit={submit}><label htmlFor="task">TASK DIRECTIVE</label><textarea id="task" value={task} onChange={e=>setTask(e.target.value)} placeholder="Describe the objective for the agent collective…" rows={5}/><label className="queue-toggle"><input type="checkbox" checked={distributed} onChange={e=>setDistributed(e.target.checked)}/> ROUTE THROUGH REDIS WORKER POOL</label><button disabled={busy || !task.trim()}>{busy ? "SUBMITTING…" : distributed ? "QUEUE DISTRIBUTED TASK  ↗" : "RUN LOCAL TASK  ↗"}</button></form></div></section>
    <section className="panel history"><div className="panel-head"><div><span className="eyebrow">03 / ACTIVITY</span><h2>Submission ledger</h2></div><button className="quiet" onClick={()=>setRuns([])}>CLEAR LOCAL</button></div>{runs.length ? runs.map(run=><div className="run-row" key={run.id}><code>{run.id}</code><span>{run.status}</span><small>{run.summary ?? "No summary returned"}</small></div>) : <p className="empty">Execution submissions made in this browser session will appear here.</p>}</section>
    <footer><span>BUMBLE A AGENT / OPEN SYSTEMS ENGINEERING</span><span>OBSERVE · DISPATCH · VERIFY</span></footer>
  </main>;
}
