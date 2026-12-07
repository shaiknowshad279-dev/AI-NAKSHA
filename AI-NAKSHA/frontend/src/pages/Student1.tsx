import React, { useEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import { BarChart, Bar as RBar, XAxis, YAxis, Tooltip, ResponsiveContainer, RadarChart, PolarGrid, PolarAngleAxis, Radar as RRadar, Legend } from "recharts";
import { Flame, Trophy, Zap, Play, Pause, RotateCcw, Check, Trash2, Search } from "lucide-react";
import { api } from "../api";
import { useAuth } from "../auth";
import { Card, Spinner, ErrorBox, Empty, Tag, Bar, Stat, useApi, Page, tooltipStyle } from "../ui";

export function Dashboard() {
  const { data: d, error, loading } = useApi<any>("/dashboard"); const lb = useApi<any>("/leaderboard");
  if (loading) return <Spinner />; if (error) return <ErrorBox msg={error} />; if (!d) return null;
  const fr = d.future_ready; const radar = [{ k: "Technical", v: fr.technical }, { k: "Analytical", v: fr.analytical }, { k: "Creative", v: fr.creative }, { k: "Human", v: fr.human }];
  return (
    <Page title="Your dashboard" sub="Progress, streaks and your best-fit career at a glance.">
      <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
        <Stat label="Level" value={d.level} sub={d.xp + " / " + d.next_level_xp + " XP"} /><Stat label="Study streak" value={<span className="flex items-center gap-1"><Flame className="h-5 w-5 text-orange-400" />{d.streak} days</span>} />
        <Stat label="Today's productivity" value={d.productivity + "%"} /><Stat label="Consistency (7 days)" value={d.consistency + "%"} />
      </div>
      <div className="grid gap-4 lg:grid-cols-3">
        <Card title="Study minutes this week" className="lg:col-span-2"><div className="h-56"><ResponsiveContainer><BarChart data={d.week}><XAxis dataKey="day" stroke="#64748b" /><YAxis stroke="#64748b" /><Tooltip {...tooltipStyle} /><Legend /><RBar dataKey="planned" fill="#334155" name="Planned" radius={4} /><RBar dataKey="completed" fill="#22d3ee" name="Completed" radius={4} /></BarChart></ResponsiveContainer></div></Card>
        <Card title={"Future-Ready Score: " + fr.overall}><div className="h-56"><ResponsiveContainer><RadarChart data={radar}><PolarGrid stroke="#334155" /><PolarAngleAxis dataKey="k" stroke="#94a3b8" /><RRadar dataKey="v" stroke="#8b5cf6" fill="#8b5cf6" fillOpacity={0.4} /></RadarChart></ResponsiveContainer></div></Card>
      </div>
      <div className="grid gap-4 lg:grid-cols-3">
        <Card title="Today's tasks">{d.today.length ? <ul className="space-y-2 text-sm">{d.today.map((t: any) => <li key={t.id} className="flex justify-between"><span className={t.done ? "text-slate-500 line-through" : ""}>{t.title}</span><span className="text-slate-500">{t.minutes}m</span></li>)}</ul> : <Empty text="No tasks today. Generate a plan in Study Planner." />}</Card>
        <Card title="Top career match">{d.top_career ? <div><div className="font-display text-xl font-bold">{d.top_career.title}</div><div className="my-2 text-3xl font-extrabold text-cyan2">{d.top_career.score}%</div><p className="text-sm text-slate-400">{d.top_career.reasons[0]}</p><Link className="btn-ghost mt-3" to="/app/careers">Explore careers</Link></div> : <Empty text="Take the career assessment to see matches." />}</Card>
        <Card title="Gentle alerts" right={<Tag kind="algo">algorithm</Tag>}><ul className="space-y-2 text-sm text-slate-300">{d.alerts.map((a: string) => <li key={a}>• {a}</li>)}</ul></Card>
      </div>
      <div className="grid gap-4 lg:grid-cols-2">
        <Card title="Badges"><div className="flex flex-wrap gap-2">{d.badges.length ? d.badges.map((b: string) => <span key={b} className="chip chip-on"><Trophy className="mr-1 h-3 w-3" />{b}</span>) : <Empty text="Finish a task to earn your first badge." />}</div></Card>
        <Card title="Class leaderboard (opt-in)">{lb.data?.rows?.length ? <ul className="space-y-1 text-sm">{lb.data.rows.map((r: any, i: number) => <li key={i} className={"flex justify-between " + (r.you ? "text-cyan2" : "")}><span>{i + 1}. {r.name}</span><span><Zap className="mr-1 inline h-3 w-3" />{r.xp} XP</span></li>)}</ul> : <Empty text="Nobody in your class has joined. Turn it on in Settings." />}<p className="mt-2 text-xs text-slate-500">{lb.data?.note}</p></Card>
      </div>
    </Page>
  );
}

const TAGS = ["math", "science", "tech", "coding", "ai", "design", "art", "business", "biology", "security", "research", "electronics", "communication", "cloud", "games"];
export function Careers() {
  const { user, refresh } = useAuth(); const [q, setQ] = useState(""); const [interest, setInterest] = useState("");
  const list = useApi<any[]>("/careers?q=" + encodeURIComponent(q) + "&interest=" + interest); const recs = useApi<any>("/recommendations");
  const [sel, setSel] = useState<string[]>([]); const [detail, setDetail] = useState<any>(null); const [cmp, setCmp] = useState<any>(null); const [err, setErr] = useState("");
  const [wi, setWi] = useState<any>(null); const [add, setAdd] = useState("Python");
  const open = async (id: string) => { setDetail(await api("/careers/" + id)); setWi(null); };
  const compare = async () => { setErr(""); try { setCmp(await api("/careers/compare?ids=" + sel.join(","))); } catch (e: any) { setErr(e.message); } };
  const setTarget = async (id: string) => { await api("/me", { method: "PUT", body: { career_target: id } }); refresh(); };
  return (
    <Page title="Career discovery" sub="Matches are calculated from your interests (40%), skills (35%) and marks (25%).">
      <Card title="Your best matches" right={<Tag kind="algo">explainable algorithm</Tag>}>
        {recs.loading ? <Spinner /> : !recs.data?.recommendations?.length ? <Empty text="Complete onboarding to see matches." /> :
          <div className="grid gap-3 md:grid-cols-3">{recs.data.recommendations.map((r: any) => (
            <div key={r.id} className="rounded-xl border border-white/10 p-4"><div className="flex justify-between"><b>{r.title}</b><span className="text-lg font-bold text-cyan2">{r.score}%</span></div>
              <Bar v={r.score} color="#8b5cf6" /><ul className="mt-2 space-y-1 text-xs text-slate-400">{r.reasons.map((x: string) => <li key={x}>• {x}</li>)}</ul>
              <div className="mt-2 text-[11px] text-slate-500">Interest {r.breakdown.interest}% · Skills {r.breakdown.skills}% · Marks {r.breakdown.aptitude}%</div>
              <button className="btn-ghost mt-3 w-full" onClick={() => open(r.id)}>View roadmap</button></div>))}</div>}
      </Card>
      <Card title="All careers">
        <div className="mb-3 flex flex-wrap gap-2"><div className="relative flex-1"><Search className="absolute left-3 top-2.5 h-4 w-4 text-slate-500" /><input aria-label="Search careers" className="input pl-9" placeholder="Search careers" value={q} onChange={(e) => setQ(e.target.value)} /></div>
          <select aria-label="Filter by interest" className="input w-40" value={interest} onChange={(e) => setInterest(e.target.value)}><option value="">All interests</option>{TAGS.map((t) => <option key={t}>{t}</option>)}</select></div>
        {list.loading ? <Spinner /> : !list.data?.length ? <Empty text="No careers match your search." /> : <div className="grid gap-3 md:grid-cols-3">{list.data.map((c) => (
          <div key={c.id} className="rounded-xl border border-white/10 p-4"><label className="flex items-start gap-2"><input type="checkbox" checked={sel.includes(c.id)} disabled={!sel.includes(c.id) && sel.length >= 3} onChange={(e) => setSel(e.target.checked ? [...sel, c.id] : sel.filter((x) => x !== c.id))} /><span><b>{c.title}</b><span className="block text-xs text-slate-400">{c.summary}</span></span></label>
            <div className="mt-2 flex gap-2"><button className="btn-ghost flex-1" onClick={() => open(c.id)}>Roadmap</button><button className="btn-ghost flex-1" onClick={() => setTarget(c.id)}>{user.career_target === c.id ? "Selected" : "Set as goal"}</button></div></div>))}</div>}
        <div className="mt-3 flex items-center gap-3"><button className="btn-primary" disabled={sel.length < 2} onClick={compare}>Compare selected ({sel.length})</button><span className="text-xs text-slate-500">Pick 2 or 3 careers</span></div>{err && <ErrorBox msg={err} />}
      </Card>
      {cmp && <Card title="Career comparison (Career Twin)" right={<Tag kind="algo">algorithm</Tag>}><div className="overflow-x-auto"><table className="w-full text-sm"><thead><tr className="text-left text-slate-400"><th className="p-2">Compare</th>{cmp.items.map((c: any) => <th key={c.id} className="p-2">{c.title}</th>)}</tr></thead><tbody>
        {[["Your fit", (c: any) => c.fit + "%"], ["Weeks to close skill gap", (c: any) => c.gap], ["Demand trend", (c: any) => c.trend], ["Degrees", (c: any) => c.degrees.join(", ")], ["Certifications", (c: any) => c.certs.join(", ")], ["Salary LPA (entry / mid / senior)", (c: any) => c.salary_inr_lpa.join(" / ")], ["Key skills", (c: any) => Object.keys(c.skills).join(", ")]].map(([l, f]: any) => <tr key={l} className="border-t border-white/10"><td className="p-2 text-slate-400">{l}</td>{cmp.items.map((c: any) => <td key={c.id} className="p-2">{f(c)}</td>)}</tr>)}</tbody></table></div><p className="mt-2 text-xs text-amber-300">{cmp.salary_note}</p></Card>}
      {detail && <Card title={detail.title + " roadmap"} right={<button className="btn-ghost" onClick={() => setDetail(null)}>Close</button>}>
        <p className="mb-3 text-sm text-slate-400">{detail.summary} Degrees: {detail.degrees.join(", ")}. Certifications: {detail.certs.join(", ")}.</p>
        <div className="grid gap-3 md:grid-cols-4">{detail.stages.map(([s, items]: any, i: number) => <div key={s} className="rounded-xl border border-white/10 p-3"><div className="text-xs text-cyan2">Stage {i + 1}</div><b>{s}</b><ul className="mt-1 space-y-1 text-xs text-slate-400">{items.map((x: string) => <li key={x}>• {x}</li>)}</ul></div>)}</div>
        <div className="mt-4 rounded-xl bg-white/5 p-3 text-sm"><b>What-if simulator:</b> if I reach level 3 in <select aria-label="Skill" className="input mx-1 inline w-40" value={add} onChange={(e) => setAdd(e.target.value)}>{["Python", "Java", "C++", "Mathematics", "Statistics", "Machine Learning", "SQL", "Cloud", "Cybersecurity", "Communication", "Design", "Git"].map((s) => <option key={s}>{s}</option>)}</select>
          <button className="btn-primary ml-1" onClick={async () => setWi(await api("/whatif?cid=" + detail.id + "&add=" + add))}>Simulate</button>
          {wi && <span className="ml-3">Fit {wi.before}% → <b className="text-cyan2">{wi.after}%</b> (about {wi.weeks} weeks of learning)</span>}</div></Card>}
    </Page>
  );
}

function Pomodoro() {
  const [sec, setSec] = useState(25 * 60); const [run, setRun] = useState(false); const [brk, setBrk] = useState(false); const ref = useRef<any>(null);
  useEffect(() => { if (!run) return; ref.current = setInterval(() => setSec((s) => s - 1), 1000); return () => clearInterval(ref.current); }, [run]);
  useEffect(() => { if (sec <= 0) { const nb = !brk; setBrk(nb); setSec(nb ? 5 * 60 : 25 * 60); } }, [sec]);
  const m = String(Math.floor(sec / 60)).padStart(2, "0"), s = String(sec % 60).padStart(2, "0");
  return <Card title={brk ? "Break time" : "Pomodoro focus"}><div className="text-center font-display text-5xl font-bold text-white" aria-live="off">{m}:{s}</div><div className="mt-3 flex justify-center gap-2"><button className="btn-primary" onClick={() => setRun(!run)}>{run ? <Pause className="h-4 w-4" /> : <Play className="h-4 w-4" />}{run ? "Pause" : "Start"}</button><button className="btn-ghost" onClick={() => { setRun(false); setBrk(false); setSec(25 * 60); }}><RotateCcw className="h-4 w-4" />Reset</button></div><p className="mt-2 text-center text-xs text-slate-500">25 minutes focus, 5 minutes break</p></Card>;
}

export function Planner() {
  const t = useApi<any[]>("/planner/tasks"); const [msg, setMsg] = useState(""); const [err, setErr] = useState("");
  const [gen, setGen] = useState({ days: 7, daily_minutes: 120, exam_date: "" }); const today = new Date().toISOString().slice(0, 10);
  const [nt, setNt] = useState({ title: "", subject: "", date: today, minutes: 30 });
  const run = async (fn: () => Promise<any>, ok: (r: any) => string) => { setErr(""); try { const r = await fn(); setMsg(ok(r)); t.reload(); } catch (e: any) { setErr(e.message); } };
  const toggle = (id: number) => run(() => api("/planner/tasks/" + id, { method: "PATCH" }), (r) => r.task.done ? "Nice work! XP: " + r.xp : "Marked as not done.");
  const days: Record<string, any[]> = {}; (t.data || []).forEach((x) => (days[x.date] ||= []).push(x));
  const missed = (t.data || []).filter((x) => x.date < today && !x.done).length;
  return (
    <Page title="Study planner" sub="Plans give weaker subjects more time. Missed tasks can be rescheduled in one tap.">
      {msg && <p className="text-sm text-cyan2">{msg}</p>}{err && <ErrorBox msg={err} />}
      <div className="grid gap-4 lg:grid-cols-3">
        <Card title="Generate a plan" right={<Tag kind="algo">algorithm</Tag>}><div className="space-y-2">
          <div><label className="label" htmlFor="gd">Days</label><input id="gd" className="input" type="number" min={1} max={30} value={gen.days} onChange={(e) => setGen({ ...gen, days: +e.target.value })} /></div>
          <div><label className="label" htmlFor="gm">Minutes per day</label><input id="gm" className="input" type="number" min={30} max={480} step={15} value={gen.daily_minutes} onChange={(e) => setGen({ ...gen, daily_minutes: +e.target.value })} /></div>
          <div><label className="label" htmlFor="ge">Exam date (optional)</label><input id="ge" className="input" type="date" value={gen.exam_date} onChange={(e) => setGen({ ...gen, exam_date: e.target.value })} /></div>
          <button className="btn-primary w-full" onClick={() => run(() => api("/planner/generate", { method: "POST", body: { ...gen, exam_date: gen.exam_date || null } }), (r) => r.created + " tasks created.")}>Generate plan</button>
          <button className="btn-ghost w-full" disabled={!missed} onClick={() => run(() => api("/planner/recover", { method: "POST" }), (r) => r.moved + " missed tasks rescheduled.")}>Study recovery ({missed} missed)</button></div></Card>
        <Pomodoro />
        <Card title="Add a task"><form className="space-y-2" onSubmit={(e) => { e.preventDefault(); run(() => api("/planner/tasks", { method: "POST", body: nt }), () => "Task added."); setNt({ ...nt, title: "" }); }}>
          <input aria-label="Task title" className="input" required placeholder="What will you study?" value={nt.title} onChange={(e) => setNt({ ...nt, title: e.target.value })} />
          <input aria-label="Subject" className="input" placeholder="Subject" value={nt.subject} onChange={(e) => setNt({ ...nt, subject: e.target.value })} />
          <div className="flex gap-2"><input aria-label="Date" className="input" type="date" value={nt.date} onChange={(e) => setNt({ ...nt, date: e.target.value })} /><input aria-label="Minutes" className="input w-24" type="number" min={5} value={nt.minutes} onChange={(e) => setNt({ ...nt, minutes: +e.target.value })} /></div>
          <button className="btn-primary w-full">Add task</button></form></Card>
      </div>
      {t.loading ? <Spinner /> : !t.data?.length ? <Empty text="No tasks yet. Generate your first plan." /> :
        Object.keys(days).sort().map((d) => <Card key={d} title={(d === today ? "Today · " : "") + new Date(d + "T00:00").toDateString()}><ul className="space-y-2">{days[d].map((x) => (
          <li key={x.id} className="flex items-center gap-3 text-sm"><button aria-label={x.done ? "Mark not done" : "Mark done"} onClick={() => toggle(x.id)} className={"flex h-6 w-6 items-center justify-center rounded-md border " + (x.done ? "border-cyan2 bg-cyan2/20" : "border-white/30")}>{x.done && <Check className="h-4 w-4 text-cyan2" />}</button>
            <span className={"flex-1 " + (x.done ? "text-slate-500 line-through" : "")}>{x.title}{x.assigned && <span className="chip ml-2">teacher</span>}</span><span className="text-slate-500">{x.minutes}m</span>
            <button aria-label="Delete task" onClick={() => run(() => api("/planner/tasks/" + x.id, { method: "DELETE" }), () => "Task removed.")}><Trash2 className="h-4 w-4 text-slate-500" /></button></li>))}</ul></Card>)}
    </Page>
  );
}
