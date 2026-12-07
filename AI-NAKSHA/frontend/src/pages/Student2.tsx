import React, { useState } from "react";
import { RadarChart, PolarGrid, PolarAngleAxis, Radar as RRadar, ResponsiveContainer, BarChart, Bar as RBar, XAxis, YAxis, Tooltip, Legend } from "recharts";
import { Mic, Volume2, ExternalLink } from "lucide-react";
import { api } from "../api";
import { useAuth } from "../auth";
import { Card, Spinner, ErrorBox, Empty, Tag, Bar, Stat, useApi, Page, tooltipStyle } from "../ui";

const VOICE: Record<string, string> = { en: "en-IN", hi: "hi-IN", te: "te-IN" };

const TOPICS = ["Explain Java classes and objects (OOP)", "What are pointers in C++?", "Java vs C++: key differences", "How does ArrayList work in Java?", "Explain C++ vector (STL)", "What is overfitting in machine learning?"];

function Answer({ text }: { text: string }) {
  const parts = text.split("```");
  return <div className="space-y-2 text-sm leading-relaxed">{parts.map((p, i) => i % 2 === 1
    ? <pre key={i} className="overflow-x-auto rounded-xl bg-black/40 p-3 text-xs text-cyan2"><code>{p.replace(/^(java|cpp|c\+\+|python|py|c|js|text)\n/i, "")}</code></pre>
    : <div key={i} className="whitespace-pre-wrap">{p}</div>)}</div>;
}

export function Copilot() {
  const { user } = useAuth(); const st = useApi<any>("/ai/status");
  const [mode, setMode] = useState("explain"); const [level, setLevel] = useState("simple"); const [text, setText] = useState(""); const [res, setRes] = useState<any>(null); const [err, setErr] = useState(""); const [busy, setBusy] = useState(false);
  const modes: [string, string][] = [["explain", "Explain"], ["code", "Explain code"], ["debug", "Find bugs"], ["summarize", "Summarize"], ["mcq", "MCQs"], ["practice", "Practice"], ["flashcards", "Flashcards"], ["notes", "Revision notes"], ["hint", "Hint"]];
  const ask = async () => { setBusy(true); setErr(""); try { setRes(await api("/copilot", { method: "POST", body: { mode, text, level } })); } catch (e: any) { setErr(e.message); } setBusy(false); };
  const listen = () => { const SR = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition; if (!SR) return setErr("Voice input is not supported in this browser. Try Chrome or Edge."); const r = new SR(); r.lang = VOICE[user.lang] || "en-IN"; r.onresult = (e: any) => setText((t) => t + " " + e.results[0][0].transcript); r.start(); };
  const speak = () => { if (!("speechSynthesis" in window)) return setErr("Spoken answers are not supported in this browser."); const u = new SpeechSynthesisUtterance(res.text.replace(/```[\s\S]*?```/g, " code example ").replace(/[*_#`]/g, "")); u.lang = VOICE[user.lang] || "en-IN"; speechSynthesis.cancel(); speechSynthesis.speak(u); };
  const upload = (f?: File) => { if (!f) return; if (!/\.(txt|md|java|cpp|c|h|py)$/i.test(f.name)) return setErr("Upload a .txt, .md, .java, .cpp or .py file, or paste the text."); f.text().then((c) => { setText(c.slice(0, 6000)); setMode(/\.(java|cpp|c|h|py)$/i.test(f.name) ? "code" : "summarize"); }); };
  return (
    <Page title="Learning copilot" sub="Ask about any topic, or paste Java, C++ or Python code to explain or debug. Answers follow your language setting.">
      {st.data && <p className="text-sm">{st.data.llm ? <Tag kind="ai">Real AI connected</Tag> : <Tag kind="demo">Built-in tutor mode</Tag>} <span className="ml-2 text-slate-500">{st.data.message}</span></p>}
      <Card>
        <div className="mb-3 flex flex-wrap gap-2">{modes.map(([k, l]) => <button key={k} onClick={() => setMode(k)} className={"chip " + (mode === k ? "chip-on" : "")}>{l}</button>)}</div>
        <div className="mb-3 flex flex-wrap gap-2">{TOPICS.map((t) => <button key={t} onClick={() => { setText(t); setMode("explain"); }} className="chip hover:bg-white/10">{t}</button>)}</div>
        <textarea aria-label="Your topic, notes or code" className="input h-36 font-mono" placeholder="e.g. Explain Java inheritance with an example. Or paste code here, then choose Explain code or Find bugs." value={text} onChange={(e) => setText(e.target.value)} />
        <div className="mt-3 flex flex-wrap items-center gap-2"><button className="btn-primary" disabled={busy || text.trim().length < 2} onClick={ask}>{busy ? "Thinking..." : "Ask copilot"}</button><button className="btn-ghost" onClick={listen}><Mic className="h-4 w-4" />Speak</button>
          <label className="btn-ghost cursor-pointer">Upload notes or code<input type="file" accept=".txt,.md,.java,.cpp,.c,.h,.py" className="hidden" onChange={(e) => upload(e.target.files?.[0])} /></label>
          <label className="ml-auto flex items-center gap-2 text-xs text-slate-400" htmlFor="lvl">Level<select id="lvl" className="input w-36" value={level} onChange={(e) => setLevel(e.target.value)}><option value="simple">Beginner</option><option value="intermediate">Intermediate</option><option value="advanced">Advanced</option></select></label></div>
      </Card>
      {err && <ErrorBox msg={err} />}
      {res && <Card title="Answer" right={<div className="flex items-center gap-2">{res.source === "llm" ? <Tag kind="ai">AI generated</Tag> : res.source === "local" ? <Tag kind="algo">built-in notes</Tag> : <Tag kind="demo">demo template</Tag>}<button className="btn-ghost" onClick={speak}><Volume2 className="h-4 w-4" />Read aloud</button></div>}><Answer text={res.text} /></Card>}
    </Page>
  );
}

export function SkillGap() {
  const { user } = useAuth(); const cid = user.career_target; const g = useApi<any>(cid ? "/skillgap/" + cid : null);
  if (!cid) return <Empty text="Choose a career goal in Career Discovery first." />;
  if (g.loading) return <Spinner />; if (g.error) return <ErrorBox msg={g.error} />; const d = g.data;
  const chart = d.rows.map((r: any) => ({ skill: r.skill, You: r.have, Needed: r.required }));
  return (
    <Page title={"Skill gap: " + d.career} sub={d.note + " Update your skill levels in Settings."}>
      <div className="grid gap-4 lg:grid-cols-2">
        <Card title="Current vs required (1-5)"><div className="h-72"><ResponsiveContainer><RadarChart data={chart}><PolarGrid stroke="#334155" /><PolarAngleAxis dataKey="skill" stroke="#94a3b8" fontSize={11} /><RRadar dataKey="Needed" stroke="#22d3ee" fill="#22d3ee" fillOpacity={0.15} /><RRadar dataKey="You" stroke="#8b5cf6" fill="#8b5cf6" fillOpacity={0.45} /><Legend /></RadarChart></ResponsiveContainer></div></Card>
        <Card title="Summary"><Stat label="Estimated learning time" value={d.total_weeks + " weeks"} sub="rough estimate" />
          <p className="mt-3 text-sm text-slate-400">Existing skills: {d.rows.filter((r: any) => r.gap === 0).map((r: any) => r.skill).join(", ") || "none yet"}.</p>
          <p className="mt-1 text-sm text-slate-400">Missing or growing: {d.rows.filter((r: any) => r.gap > 0).map((r: any) => r.skill).join(", ") || "none"}.</p></Card>
      </div>
      <Card title="Priority skills and learning resources"><div className="space-y-3">{d.rows.map((r: any) => (
        <div key={r.skill} className="rounded-xl border border-white/10 p-3"><div className="flex items-center justify-between"><b>{r.skill}</b><span className={"chip " + (r.priority === "High" ? "border-red-400 text-red-300" : r.priority === "Done" ? "chip-on" : "")}>{r.priority} · level {r.have}/{r.required} · ~{r.weeks}w</span></div>
          <Bar v={(r.have / r.required) * 100} /><div className="mt-2 flex flex-wrap gap-3 text-xs">{r.resources.map((x: any) => <a key={x.url} className="text-cyan2 hover:underline" href={x.url} target="_blank" rel="noreferrer">{x.name} <ExternalLink className="inline h-3 w-3" /></a>)}</div></div>))}</div></Card>
      <Card title="Knowledge graph: subject → skill → career"><KG d={d} user={user} /></Card>
    </Page>
  );
}
function KG({ d, user }: any) {
  const subs = Object.keys(user.subjects || {}).slice(0, 5); const skills = d.rows.slice(0, 6).map((r: any) => r.skill);
  const link: Record<string, string[]> = { Mathematics: ["Mathematics", "Statistics", "Machine Learning", "Algorithms"], Science: ["Research", "Biology", "Electronics"], Physics: ["Electronics", "Robotics", "Mathematics"], "Computer Science": ["Python", "Algorithms", "Web Development", "Software Engineering"], Programming: ["Python", "Algorithms", "Software Engineering"], English: ["Communication"] };
  const y = (i: number, n: number) => 30 + i * (240 / Math.max(1, n - 1));
  return <div className="overflow-x-auto"><svg viewBox="0 0 640 300" className="min-w-[560px]" role="img" aria-label="Knowledge graph">
    {subs.map((s, i) => skills.map((k: string, j: number) => (link[s] || []).includes(k) && <line key={s + k} x1={110} y1={y(i, subs.length)} x2={320} y2={y(j, skills.length)} stroke="#3b82f6" strokeOpacity={0.5} />))}
    {skills.map((k: string, j: number) => <line key={k} x1={320} y1={y(j, skills.length)} x2={530} y2={150} stroke="#8b5cf6" strokeOpacity={0.5} />)}
    {subs.map((s, i) => <g key={s}><circle cx={110} cy={y(i, subs.length)} r={6} fill="#3b82f6" /><text x={100} y={y(i, subs.length) + 4} textAnchor="end" fill="#cbd5e1" fontSize={11}>{s}</text></g>)}
    {skills.map((k: string, j: number) => <g key={k}><circle cx={320} cy={y(j, skills.length)} r={6} fill="#22d3ee" /><text x={332} y={y(j, skills.length) + 4} fill="#cbd5e1" fontSize={11}>{k}</text></g>)}
    <circle cx={530} cy={150} r={9} fill="#8b5cf6" /><text x={530} y={175} textAnchor="middle" fill="#fff" fontSize={12}>{d.career}</text></svg></div>;
}

export function FutureRadar() {
  const r = useApi<any>("/radar"); if (r.loading) return <Spinner />; if (r.error) return <ErrorBox msg={r.error} />; const d = r.data;
  return (
    <Page title="Future career radar" sub="What is rising in the AI era."><p className="rounded-xl border border-amber-400/40 bg-amber-400/10 p-3 text-sm text-amber-200">{d.note}</p>
      <div className="grid gap-4 lg:grid-cols-2">
        <Card title="Career demand indicator (illustrative)" right={<Tag kind="demo">sample data</Tag>}><div className="h-64"><ResponsiveContainer><BarChart data={d.demand.map(([k, v]: any) => ({ k, v }))} layout="vertical"><XAxis type="number" domain={[0, 100]} stroke="#64748b" /><YAxis type="category" dataKey="k" width={110} stroke="#94a3b8" fontSize={12} /><Tooltip {...tooltipStyle} /><RBar dataKey="v" fill="#8b5cf6" radius={4} name="Index" /></BarChart></ResponsiveContainer></div></Card>
        <Card title="Important future skills (illustrative)" right={<Tag kind="demo">sample data</Tag>}><div className="space-y-3">{d.skills.map(([k, v]: any) => <div key={k}><div className="mb-1 flex justify-between text-sm"><span>{k}</span><span className="text-slate-500">{v}</span></div><Bar v={v} color="#22d3ee" /></div>)}</div></Card>
        <Card title="Industry trends"><ul className="space-y-1 text-sm">{d.trends.map((t: string) => <li key={t}>• {t}</li>)}</ul></Card>
        <Card title="Human skills that complement AI"><div className="flex flex-wrap gap-2">{d.human_skills.map((t: string) => <span key={t} className="chip chip-on">{t}</span>)}</div></Card>
      </div></Page>
  );
}

export function Projects() {
  const { user } = useAuth(); const [level, setLevel] = useState(""); const p = useApi<any>("/projects?level=" + level);
  return (
    <Page title="Project generator" sub={"Projects for your goal: " + (user.career_target || "choose a career in Career Discovery")}>
      <div className="flex gap-2">{["", "Beginner", "Intermediate", "Advanced"].map((l) => <button key={l} onClick={() => setLevel(l)} className={"chip " + (level === l ? "chip-on" : "")}>{l || "All"}</button>)}</div>
      {p.loading ? <Spinner /> : p.error ? <ErrorBox msg={p.error} /> : <div className="grid gap-4 md:grid-cols-3">{p.data.projects.map((x: any) => (
        <Card key={x.title} title={x.title} right={<span className="chip">{x.level}</span>}><p className="text-sm text-slate-300">{x.problem}</p>
          <div className="mt-3 text-xs text-slate-400"><b className="text-slate-200">Technologies:</b> {x.tech.join(", ")}</div>
          <div className="mt-2 text-xs text-slate-400"><b className="text-slate-200">Objectives:</b><ul>{x.objectives.map((o: string) => <li key={o}>• {o}</li>)}</ul></div>
          <div className="mt-2 text-xs text-slate-400"><b className="text-slate-200">Roadmap:</b><ul>{x.roadmap.map((o: string) => <li key={o}>• {o}</li>)}</ul></div>
          <div className="mt-2 text-xs text-slate-400"><b className="text-slate-200">Output:</b> {x.output}</div></Card>))}</div>}
      {p.data && <p className="text-xs text-slate-500">GitHub tip: {p.data.github_tip} Source: {p.data.source}.</p>}
    </Page>
  );
}

export function Resume() {
  const { user, refresh } = useAuth(); const r = useApi<any>("/resume"); const [proj, setProj] = useState({ title: "", desc: "" }); const [ach, setAch] = useState(""); const [gh, setGh] = useState(""); const [err, setErr] = useState("");
  const save = async (profile: any) => { try { await api("/me", { method: "PUT", body: { profile } }); await refresh(); r.reload(); } catch (e: any) { setErr(e.message); } };
  if (r.loading) return <Spinner />; if (r.error) return <ErrorBox msg={r.error} />; const d = r.data; const p = d.profile;
  return (
    <Page title="Resume & digital student passport" sub={d.note}>{err && <ErrorBox msg={err} />}
      <div className="grid gap-4 lg:grid-cols-3">
        <Card title={"Resume completeness: " + d.score + "%"}><Bar v={d.score} color="#22d3ee" /><ul className="mt-3 space-y-1 text-sm">{d.checks.map((c: any) => <li key={c.label} className={c.ok ? "text-cyan2" : "text-slate-400"}>{c.ok ? "✓" : "○"} {c.label}</li>)}</ul></Card>
        <Card title="Add a project"><div className="space-y-2"><input aria-label="Project title" className="input" placeholder="Project title" value={proj.title} onChange={(e) => setProj({ ...proj, title: e.target.value })} /><textarea aria-label="Description" className="input" placeholder="What you built and used" value={proj.desc} onChange={(e) => setProj({ ...proj, desc: e.target.value })} />
          <button className="btn-primary w-full" disabled={!proj.title} onClick={() => { save({ ...p, projects: [...(p.projects || []), proj] }); setProj({ title: "", desc: "" }); }}>Save project</button></div></Card>
        <Card title="Achievements and GitHub"><div className="space-y-2"><input aria-label="Achievement" className="input" placeholder="Real achievement (e.g. 2nd place, school science fair)" value={ach} onChange={(e) => setAch(e.target.value)} /><button className="btn-primary w-full" disabled={!ach} onClick={() => { save({ ...p, achievements: [...(p.achievements || []), ach] }); setAch(""); }}>Add achievement</button>
          <input aria-label="GitHub URL" className="input" placeholder="https://github.com/you" value={gh} onChange={(e) => setGh(e.target.value)} /><button className="btn-ghost w-full" disabled={!gh} onClick={() => save({ ...p, github: gh })}>Save GitHub link</button></div></Card>
      </div>
      <Card title="Your resume" right={<button className="btn-ghost" onClick={() => window.print()}>Print / save as PDF</button>}><div className="space-y-3 rounded-xl bg-white p-6 text-slate-800">
        <h2 className="!text-slate-900 text-2xl font-bold">{d.name}</h2><div className="text-sm">{d.email}{p.github && " · " + p.github}</div>
        {d.goals && <p className="text-sm"><b>Objective:</b> {d.goals}</p>}{p.education && <p className="text-sm"><b>Education:</b> {p.education}</p>}
        <p className="text-sm"><b>Skills:</b> {Object.entries(d.skills).map(([k, v]) => k + " (" + v + "/5)").join(", ") || "Add skills in Settings"}</p>
        {(p.projects || []).length > 0 && <div className="text-sm"><b>Projects</b><ul>{p.projects.map((x: any, i: number) => <li key={i}>• {x.title}: {x.desc}</li>)}</ul></div>}
        {(p.achievements || []).length > 0 && <div className="text-sm"><b>Achievements</b><ul>{p.achievements.map((x: string, i: number) => <li key={i}>• {x}</li>)}</ul></div>}</div></Card>
      <Card title="Digital student passport" right={<Tag kind="demo">self-reported, not externally verified</Tag>}><p className="text-sm text-slate-400">XP {user.xp} · {Object.keys(d.skills).length} skills · {(p.projects || []).length} projects · {(p.achievements || []).length} achievements</p></Card>
      <Card title="Internship checklist"><ul className="text-sm">{d.internship_checklist.map((c: string) => <li key={c}>☐ {c}</li>)}</ul></Card>
    </Page>
  );
}

export function Interview() {
  const [kind, setKind] = useState("technical"); const [qs, setQs] = useState<string[]>([]); const [i, setI] = useState(0); const [ans, setAns] = useState(""); const [res, setRes] = useState<any>(null); const [err, setErr] = useState(""); const [scores, setScores] = useState<number[]>([]);
  const start = async (k: string) => { setKind(k); setErr(""); try { const r = await api("/interview/questions", { method: "POST", body: { kind: k } }); setQs(r.questions); setI(0); setRes(null); setAns(""); setScores([]); } catch (e: any) { setErr(e.message); } };
  const submit = async () => { setErr(""); try { const r = await api("/interview/evaluate", { method: "POST", body: { question: qs[i], answer: ans } }); setRes(r); setScores([...scores, r.score]); } catch (e: any) { setErr(e.message); } };
  const next = () => { setI(i + 1); setAns(""); setRes(null); };
  return (
    <Page title="Mock interview studio" sub="Practice, get feedback on clarity and completeness, then improve."><div className="flex gap-2"><button className="btn-primary" onClick={() => start("technical")}>Technical round</button><button className="btn-ghost" onClick={() => start("hr")}>HR round</button></div>
      {err && <ErrorBox msg={err} />}{!qs.length && <Empty text="Pick a round to begin." />}
      {qs.length > 0 && i < qs.length && <Card title={"Question " + (i + 1) + " of " + qs.length}><p className="mb-3 text-lg">{qs[i]}</p><textarea aria-label="Your answer" className="input h-32" value={ans} onChange={(e) => setAns(e.target.value)} placeholder="Type your answer. Use a real example." />
        {!res ? <button className="btn-primary mt-3" disabled={!ans.trim()} onClick={submit}>Get feedback</button> : <div className="mt-4 space-y-2 text-sm"><div className="flex items-center gap-3"><b className="text-2xl text-cyan2">{res.score}/100</b><Tag kind="algo">{res.source}</Tag></div><div>Clarity {res.clarity} · Structure {res.structure} · Completeness {res.completeness}</div><ul>{res.feedback.map((f: string) => <li key={f}>• {f}</li>)}</ul><p className="text-slate-400">{res.improved}</p>{res.ai_feedback && <div className="whitespace-pre-wrap rounded-xl bg-violet2/10 p-3">{res.ai_feedback}</div>}<button className="btn-primary" onClick={next}>{i + 1 < qs.length ? "Next question" : "Finish"}</button></div>}</Card>}
      {qs.length > 0 && i >= qs.length && <Card title="Interview readiness score"><div className="font-display text-4xl font-bold text-cyan2">{Math.round(scores.reduce((a, b) => a + b, 0) / Math.max(1, scores.length))}/100</div><p className="mt-2 text-sm text-slate-400">Based on the rule-based rubric. A real interviewer may weigh other things too.</p></Card>}
    </Page>
  );
}

export function Exams() {
  const [topic, setTopic] = useState("Python"); const [quiz, setQuiz] = useState<any>(null); const [pick, setPick] = useState<Record<number, number>>({}); const [done, setDone] = useState(false); const [err, setErr] = useState(""); const an = useApi<any>("/exams/analytics");
  const load = async () => { setErr(""); setDone(false); setPick({}); try { setQuiz(await api("/exams/quiz?topic=" + encodeURIComponent(topic))); } catch (e: any) { setErr(e.message); setQuiz(null); } };
  const score = quiz ? quiz.questions.filter((q: any, i: number) => pick[i] === q.answer).length : 0;
  const finish = async () => { setDone(true); await api("/exams/submit", { method: "POST", body: { topic, score, total: quiz.questions.length } }); an.reload(); };
  return (
    <Page title="Exam preparation" sub="Practice tests, weak-topic detection and a readiness indicator.">
      <div className="grid gap-4 lg:grid-cols-3">
        <Card title={"Readiness: " + (an.data?.readiness ?? 0) + "%"}><Bar v={an.data?.readiness || 0} color="#22d3ee" /><p className="mt-3 text-sm text-slate-400">Weak topics: {an.data?.weak?.join(", ") || "none detected yet"}</p>
          {an.data?.revision?.length > 0 && <div className="mt-2 text-xs text-slate-400"><b className="text-slate-200">Revision schedule</b>{an.data.revision.map((r: any) => <div key={r.topic}>{r.topic}: revise in {r.in_days} day(s)</div>)}</div>}</Card>
        <Card title="Topic performance" className="lg:col-span-2">{an.data?.topics?.length ? <div className="h-40"><ResponsiveContainer><BarChart data={an.data.topics}><XAxis dataKey="topic" stroke="#64748b" /><YAxis domain={[0, 100]} stroke="#64748b" /><Tooltip {...tooltipStyle} /><RBar dataKey="avg" fill="#3b82f6" radius={4} name="Average %" /></BarChart></ResponsiveContainer></div> : <Empty text="Take a practice test to see analytics." />}</Card></div>
      <Card title="Practice test" right={<Tag kind="demo">demo question bank</Tag>}><div className="flex gap-2"><select aria-label="Topic" className="input w-56" value={topic} onChange={(e) => setTopic(e.target.value)}>{["Python", "Java", "C++", "Mathematics", "Machine Learning"].map((t) => <option key={t}>{t}</option>)}</select><button className="btn-primary" onClick={load}>Start test</button></div>
        {err && <div className="mt-3"><ErrorBox msg={err} /></div>}
        {quiz && <div className="mt-4 space-y-4">{quiz.questions.map((q: any, qi: number) => <div key={qi}><p className="mb-2 text-sm font-medium">{qi + 1}. {q.q}</p><div className="grid gap-2 md:grid-cols-2">{q.options.map((o: string, oi: number) => (
          <button key={oi} disabled={done} onClick={() => setPick({ ...pick, [qi]: oi })} className={"rounded-xl border p-2 text-left text-sm " + (done ? (oi === q.answer ? "border-cyan2 bg-cyan2/10" : pick[qi] === oi ? "border-red-400 bg-red-500/10" : "border-white/10") : pick[qi] === oi ? "border-violet2 bg-violet2/20" : "border-white/10")}>{o}</button>))}</div>{done && <p className="mt-1 text-xs text-slate-400">{q.explanation}</p>}</div>)}
          {!done ? <button className="btn-primary" disabled={Object.keys(pick).length < quiz.questions.length} onClick={finish}>Submit test</button> : <p className="text-lg font-bold text-cyan2">Score: {score}/{quiz.questions.length}. +{score * 10} XP</p>}</div>}</Card>
    </Page>
  );
}

export function Resources() {
  const r = useApi<any>("/resources"); if (r.loading) return <Spinner />; if (r.error) return <ErrorBox msg={r.error} />; const d = r.data;
  return (
    <Page title={"Learning resources: " + d.career} sub={d.note}>
      <Card title="Free learning platforms by skill"><div className="grid gap-2 md:grid-cols-2">{d.resources.map((x: any) => <a key={x.url} href={x.url} target="_blank" rel="noreferrer" className="flex items-center justify-between rounded-xl border border-white/10 p-3 text-sm hover:bg-white/5"><span><b>{x.name}</b><span className="block text-xs text-slate-500">{x.skill}</span></span><ExternalLink className="h-4 w-4 text-cyan2" /></a>)}</div></Card>
      <Card title="Opportunity matcher: competitions, internships, scholarships"><div className="grid gap-2 md:grid-cols-3">{d.opportunities.map((x: any) => <a key={x.url} href={x.url} target="_blank" rel="noreferrer" className="rounded-xl border border-white/10 p-3 text-sm hover:bg-white/5"><b>{x.name}</b><span className="block text-xs text-slate-500">{x.type}</span></a>)}</div></Card>
    </Page>
  );
}
