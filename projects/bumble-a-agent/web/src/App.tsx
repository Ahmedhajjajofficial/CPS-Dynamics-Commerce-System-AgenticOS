import { useEffect, useState } from "react";

type Agent = { name: string; description?: string; status?: string };
type Health = { status: string; version?: string };
const API = import.meta.env.VITE_BUMBLE_API ?? "";

export default function App() {
  const [health, setHealth] = useState<Health | null>(null);
  const [agents, setAgents] = useState<Agent[]>([]);
  const [task, setTask] = useState("");
  const [runs, setRuns] = useState<Array<{run_id:string;status:string;result?:unknown}>>([]);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function refresh() {
    try {
      const [h, a] = await Promise.all([fetch(API + "/health"), fetch(API + "/agents")]);
      if (!h.ok || !a.ok) throw new Error("API request failed");
      setHealth(await h.json()); const payload = await a.json();
      setAgents(Array.isArray(payload) ? payload : payload.agents ?? []);
      setError("");
    } catch (e) { setError(e instanceof Error ? e.message : "Connection failed"); }
  }
  useEffect(() => { void refresh(); const timer = window.setInterval(() => void refresh(), 10000); return () => window.clearInterval(timer); }, []);

  async function submit(e: React.FormEvent) {
    e.preventDefault(); if (!task.trim()) return;
    setBusy(true); setError("");
    try {
      const response = await fetch(API + "/runs", {method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({task})});
      if (!response.ok) throw new Error(await response.text());
      const data = await response.json(); setRuns(current => [{run_id:data.run_id ?? data.id ?? "submitted",status:data.status ?? "accepted",result:data}, ...current]);
      setTask("");
    } catch (e) { setError(e instanceof Error ? e.message : "Run submission failed"); }
    finally { setBusy(false); }
  }

  return <main className="shell">
    <header><div className="brand"><span className="mark">B</span><div><b>BUMBLE</b><small>AGENTIC SYSTEMS / CONTROL PLANE</small></div></div><div className="top-meta"><span className="pulse"/> LIVE TELEMETRY <span className="version">B1 / FOUNDATION</span></div></header>
    <section className="hero"><div><p className="eyebrow">OPERATIONS OVERVIEW / 001</p><h1>Command the<br/><em>collective.</em></h1><p className="lede">A clear view into orchestration, worker capacity and execution flow.</p></div><div className="health-card"><span className="eyebrow">CONTROL PLANE</span><strong>{health?.status?.toUpperCase() ?? "CONNECTING"}</strong><small>{health?.version ?? "API VERSION UNKNOWN"}</small><span className={health?.status === "ok" ? "status-dot" : "status-dot muted"}/></div></section>
    {error && <div className="error">{error} — verify the Bumble API is running at localhost:8000.</div>}
    <section className="metrics"><article><span>REGISTERED AGENTS</span><b>{agents.length.toString().padStart(2,"0")}</b><small>discovered from runtime</small></article><article><span>RECENT SUBMISSIONS</span><b>{runs.length.toString().padStart(2,"0")}</b><small>this console session</small></article><article><span>TRANSPORT</span><b>REST</b><small>gRPC optional module</small></article><article><span>MEMORY LAYER</span><b>SQL / VECTOR</b><small>adapter availability varies</small></article></section>
    <section className="workspace"><div className="panel agents"><div className="panel-head"><div><span className="eyebrow">01 / RUNTIME</span><h2>Agent registry</h2></div><span className="count">{agents.length} NODES</span></div>{agents.length ? agents.map((agent,i)=><div className="agent-row" key={agent.name ?? i}><span className="agent-index">{String(i+1).padStart(2,"0")}</span><div><b>{agent.name ?? "Unnamed agent"}</b><small>{agent.description ?? "Registered execution worker"}</small></div><span className="tag">{agent.status ?? "READY"}</span></div>) : <p className="empty">No agents returned yet. Check API connectivity.</p>}</div>
    <div className="panel launch"><div className="panel-head"><div><span className="eyebrow">02 / DISPATCH</span><h2>New execution</h2></div><span className="spark">✳</span></div><form onSubmit={submit}><label htmlFor="task">TASK DIRECTIVE</label><textarea id="task" value={task} onChange={e=>setTask(e.target.value)} placeholder="Describe the objective for the agent collective…" rows={5}/><button disabled={busy || !task.trim()}>{busy ? "SUBMITTING…" : "DISPATCH TASK  ↗"}</button></form></div></section>
    <section className="panel history"><div className="panel-head"><div><span className="eyebrow">03 / ACTIVITY</span><h2>Submission ledger</h2></div><button className="quiet" onClick={()=>setRuns([])}>CLEAR LOCAL</button></div>{runs.length ? runs.map(run=><div className="run-row" key={run.run_id}><code>{run.run_id}</code><span>{run.status}</span><small>{JSON.stringify(run.result ?? {})}</small></div>) : <p className="empty">Execution submissions made in this browser session will appear here.</p>}</section>
    <footer><span>BUMBLE A AGENT / OPEN SYSTEMS ENGINEERING</span><span>OBSERVE · DISPATCH · VERIFY</span></footer>
  </main>;
}
