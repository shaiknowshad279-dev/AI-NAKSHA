import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import { BarChart, Bar as RBar, XAxis, YAxis, Tooltip, ResponsiveContainer, AreaChart, Area, Legend } from "recharts";
import { api } from "../api";
import { useAuth } from "../auth";
import { LANGS } from "../i18n";
import { Card, Spinner, ErrorBox, Empty, Tag, Bar, Stat, useApi, Page, tooltipStyle } from "../ui";

const TAGS = ["math", "science", "tech", "coding", "ai", "design", "art", "business", "biology", "security", "research", "electronics", "communication", "cloud", "games"];
const SKILLS = ["Python", "Mathematics", "Statistics", "Machine Learning", "Deep Learning", "Data Analysis", "SQL", "Web Development", "Algorithms", "Software Engineering", "Cloud", "Networking", "Cybersecurity", "Electronics", "Robotics", "Biology", "Design", "Communication", "Problem Solving", "Research", "Leadership", "Creativity", "Git", "Java", "C++"];

export function Onboarding() {
  const { refresh } = useAuth(); const nav = useNavigate(); const [step, setStep] = useState(1);
  const [interests, setInterests] = useState<string[]>([]); const [subjects, setSubjects] = useState<Record<string, number>>({ Mathematics: 70, Science: 70, English: 70, "Computer Science": 70 });
  const [skills, setSkills] = useState<Record<string, number>>({}); const [err, setErr] = useState(""); const [busy, setBusy] = useState(false);
  const finish = async () => { setBusy(true); setErr(""); try { await api("/assessment", { method: "POST", body: { interests, subjects, skills } }); await refresh(); nav("/app/careers"); } catch (e: any) { setErr(e.message); } setBusy(false); };
  return (
    <Page title="Let's personalise AI NAKSHA" sub={"Step " + step + " of 3. Your answers stay on your account and can be edited in Settings."}>
      {err && <ErrorBox msg={err} />}
      {step === 1 && <Card title="What are you curious about? (pick 2 or more)"><div className="flex flex-wrap gap-2">{TAGS.map((t) => <button key={t} onClick={() => setInterests(interests.includes(t) ? interests.filter((x) => x !== t) : [...interests, t])} className={"chip " + (interests.includes(t) ? "chip-on" : "")}>{t}</button>)}</div><button className="btn-primary mt-4" disabled={interests.length < 2} onClick={() => setStep(2)}>Next</button></Card>}
      {step === 2 && <Card title="Your recent marks (%)"><div className="grid gap-3 md:grid-cols-2">{Object.keys(subjects).map((s) => <div key={s}><label className="label" htmlFor={s}>{s}: {subjects[s]}%</label><input id={s} type="range" min={0} max={100} className="w-full" value={subjects[s]} onChange={(e) => setSubjects({ ...subjects, [s]: +e.target.value })} /></div>)}</div><div className="mt-4 flex gap-2"><button className="btn-ghost" onClick={() => setStep(1)}>Back</button><button className="btn-primary" onClick={() => setStep(3)}>Next</button></div></Card>}
      {step === 3 && <Card title="Skills you already have (0 = none, 5 = expert)"><SkillSliders skills={skills} setSkills={setSkills} /><div className="mt-4 flex gap-2"><button className="btn-ghost" onClick={() => setStep(2)}>Back</button><button className="btn-primary" disabled={busy} onClick={finish}>{busy ? "Calculating..." : "See my careers"}</button></div></Card>}
    </Page>
  );
}
function SkillSliders({ skills, setSkills }: any) {
  return <div className="grid gap-3 md:grid-cols-3">{SKILLS.map((s) => <div key={s}><label className="label" htmlFor={"sk" + s}>{s}: {skills[s] || 0}</label><input id={"sk" + s} type="range" min={0} max={5} className="w-full" value={skills[s] || 0} onChange={(e) => setSkills({ ...skills, [s]: +e.target.value })} /></div>)}</div>;
}

export function Teacher() {
  const t = useApi<any>("/teacher/overview"); const [sel, setSel] = useState<number[]>([]); const [a, setA] = useState({ title: "", subject: "", date: new Date().toISOString().slice(0, 10), minutes: 30 }); const [msg, setMsg] = useState(""); const [err, setErr] = useState("");
  if (t.loading) return <Spinner />; if (t.error) return <ErrorBox msg={t.error} />; const d = t.data;
  const assign = async () => { setErr(""); try { const r = await api("/teacher/assign", { method: "POST", body: { ...a, student_ids: sel } }); setMsg("Assigned to " + r.assigned + " student(s)."); } catch (e: any) { setErr(e.message); } };
  return (
    <Page title="Teacher dashboard" sub={d.privacy}>
      <div className="grid grid-cols-2 gap-4 lg:grid-cols-3"><Stat label="Students" value={d.students.length} /><Stat label="Class average" value={d.class_avg + "%"} /><Stat label="Common learning gaps" value={d.learning_gaps.length} /></div>
      <div className="grid gap-4 lg:grid-cols-2">
        <Card title="Average marks by student"><div className="h-60"><ResponsiveContainer><BarChart data={d.students.map((s: any) => ({ n: s.name.split(" ")[0], avg: s.avg, consistency: s.consistency }))}><XAxis dataKey="n" stroke="#64748b" /><YAxis stroke="#64748b" /><Tooltip {...tooltipStyle} /><Legend /><RBar dataKey="avg" fill="#3b82f6" name="Average %" radius={4} /><RBar dataKey="consistency" fill="#22d3ee" name="Consistency %" radius={4} /></BarChart></ResponsiveContainer></div></Card>
        <Card title="Learning gaps (subjects below 60%)">{d.learning_gaps.length ? d.learning_gaps.map((g: any) => <div key={g.subject} className="flex justify-between border-b border-white/10 py-2 text-sm"><span>{g.subject}</span><span className="text-slate-400">{g.students} student(s)</span></div>) : <Empty text="No gaps detected." />}</Card>
      </div>
      <Card title="Students and assignments"><div className="overflow-x-auto"><table className="w-full text-sm"><thead className="text-left text-slate-400"><tr><th className="p-2"></th><th>Name</th><th>Level</th><th>Avg</th><th>Streak</th><th>Consistency</th><th>Needs support</th></tr></thead><tbody>{d.students.map((s: any) => (
        <tr key={s.id} className="border-t border-white/10"><td className="p-2"><input type="checkbox" aria-label={"Select " + s.name} checked={sel.includes(s.id)} onChange={(e) => setSel(e.target.checked ? [...sel, s.id] : sel.filter((x) => x !== s.id))} /></td><td>{s.name}</td><td>{s.level}</td><td>{s.avg}%</td><td>{s.streak}d</td><td>{s.consistency}%</td><td>{s.weak.join(", ") || "-"}</td></tr>))}</tbody></table></div>
        <div className="mt-4 grid gap-2 md:grid-cols-5"><input aria-label="Assignment title" className="input md:col-span-2" placeholder="Assignment title" value={a.title} onChange={(e) => setA({ ...a, title: e.target.value })} /><input aria-label="Subject" className="input" placeholder="Subject" value={a.subject} onChange={(e) => setA({ ...a, subject: e.target.value })} /><input aria-label="Due date" className="input" type="date" value={a.date} onChange={(e) => setA({ ...a, date: e.target.value })} /><button className="btn-primary" disabled={!a.title || !sel.length} onClick={assign}>Assign to {sel.length}</button></div>
        {msg && <p className="mt-2 text-sm text-cyan2">{msg}</p>}{err && <ErrorBox msg={err} />}</Card>
    </Page>
  );
}

export function Parent() {
  const p = useApi<any>("/parent/overview"); if (p.loading) return <Spinner />; if (p.error) return <ErrorBox msg={p.error} />; const d = p.data; const c = d.child;
  return (
    <Page title={"Learning progress: " + c.name} sub="A positive overview focused on effort and growth.">
      <div className="grid grid-cols-2 gap-4 lg:grid-cols-4"><Stat label="Study consistency" value={c.consistency + "%"} /><Stat label="Streak" value={c.streak + " days"} /><Stat label="Tasks completed" value={c.tasks_done} /><Stat label="Future-ready score" value={c.future_ready} /></div>
      <div className="grid gap-4 lg:grid-cols-2">
        <Card title="Study minutes this week"><div className="h-52"><ResponsiveContainer><AreaChart data={d.week}><XAxis dataKey="day" stroke="#64748b" /><YAxis stroke="#64748b" /><Tooltip {...tooltipStyle} /><Area dataKey="completed" stroke="#22d3ee" fill="#22d3ee" fillOpacity={0.25} name="Completed" /></AreaChart></ResponsiveContainer></div></Card>
        <Card title="Career exploration"><p className="text-sm">Current goal: <b>{d.career_progress.target || "not chosen yet"}</b></p><div className="mt-2 flex flex-wrap gap-2">{d.career_progress.interests.map((i: string) => <span className="chip" key={i}>{i}</span>)}</div>
          <div className="mt-3 flex flex-wrap gap-2">{d.badges.map((b: string) => <span key={b} className="chip chip-on">{b}</span>)}</div></Card>
      </div>
      <Card title="Ways to help"><ul className="space-y-1 text-sm">{d.tips.map((t: string) => <li key={t}>• {t}</li>)}</ul></Card>
    </Page>
  );
}

export function Admin() {
  const s = useApi<any>("/admin/stats"); const u = useApi<any[]>("/admin/users"); const [err, setErr] = useState("");
  if (s.loading) return <Spinner />; if (s.error) return <ErrorBox msg={s.error} />; const d = s.data;
  const upd = async (id: number, body: any) => { setErr(""); try { await api("/admin/users/" + id, { method: "PUT", body }); u.reload(); s.reload(); } catch (e: any) { setErr(e.message); } };
  return (
    <Page title="Admin dashboard" sub="Platform analytics and role management.">
      <div className="grid grid-cols-2 gap-4 lg:grid-cols-5"><Stat label="Students" value={d.students} /><Stat label="Active (7 days)" value={d.active_7d} /><Stat label="Assessments done" value={d.assessments} /><Stat label="Task completion" value={d.task_completion + "%"} /><Stat label="Quiz attempts" value={d.quiz_attempts} /></div>
      <div className="grid gap-4 lg:grid-cols-2">
        <Card title="Career goals chosen (real data)">{d.career_choices.length ? <div className="h-56"><ResponsiveContainer><BarChart data={d.career_choices} layout="vertical"><XAxis type="number" allowDecimals={false} stroke="#64748b" /><YAxis type="category" dataKey="career" width={130} stroke="#94a3b8" fontSize={12} /><Tooltip {...tooltipStyle} /><RBar dataKey="count" fill="#8b5cf6" radius={4} /></BarChart></ResponsiveContainer></div> : <Empty text="No career goals chosen yet." />}</Card>
        <Card title="User growth" right={<Tag kind="demo">sample data</Tag>}><div className="h-56"><ResponsiveContainer><AreaChart data={d.sample_growth.months.map((m: string, i: number) => ({ m, users: d.sample_growth.users[i] }))}><XAxis dataKey="m" stroke="#64748b" /><YAxis stroke="#64748b" /><Tooltip {...tooltipStyle} /><Area dataKey="users" stroke="#3b82f6" fill="#3b82f6" fillOpacity={0.3} /></AreaChart></ResponsiveContainer></div></Card>
      </div>
      <Card title="User and role management">{err && <ErrorBox msg={err} />}<div className="overflow-x-auto"><table className="w-full text-sm"><thead className="text-left text-slate-400"><tr><th className="p-2">Name</th><th>Email</th><th>Role</th><th>Status</th></tr></thead><tbody>{(u.data || []).map((x) => (
        <tr key={x.id} className="border-t border-white/10"><td className="p-2">{x.name}</td><td>{x.email}</td><td><select aria-label={"Role for " + x.name} className="input w-28" value={x.role} onChange={(e) => upd(x.id, { role: e.target.value })}>{["student", "teacher", "parent", "admin"].map((r) => <option key={r}>{r}</option>)}</select></td><td><button className="btn-ghost" onClick={() => upd(x.id, { active: !x.active })}>{x.active ? "Disable" : "Enable"}</button></td></tr>))}</tbody></table></div></Card>
    </Page>
  );
}

export function SettingsPage() {
  const { user, refresh } = useAuth(); const [f, setF] = useState<any>({ name: user.name, lang: user.lang, level: user.level, goals: user.goals, show_leaderboard: user.show_leaderboard, child_email: user.child_email || "" });
  const [skills, setSkills] = useState<Record<string, number>>(user.skills || {}); const [subjects, setSubjects] = useState<Record<string, number>>(user.subjects || {}); const [ns, setNs] = useState(""); const [msg, setMsg] = useState(""); const [err, setErr] = useState("");
  const save = async () => { setErr(""); setMsg(""); try { await api("/me", { method: "PUT", body: { ...f, ...(user.role === "student" ? { skills, subjects } : {}) } }); await refresh(); setMsg("Saved."); } catch (e: any) { setErr(e.message); } };
  return (
    <Page title="Settings" sub="Edit your profile, language and privacy.">
      {msg && <p className="text-sm text-cyan2">{msg}</p>}{err && <ErrorBox msg={err} />}
      <Card title="Profile"><div className="grid gap-3 md:grid-cols-2">
        <div><label className="label" htmlFor="sn">Name</label><input id="sn" className="input" value={f.name} onChange={(e) => setF({ ...f, name: e.target.value })} /></div>
        <div><label className="label" htmlFor="sl">Language (interface and AI answers)</label><select id="sl" className="input" value={f.lang} onChange={(e) => setF({ ...f, lang: e.target.value })}>{Object.entries(LANGS).map(([k, v]) => <option key={k} value={k}>{v}</option>)}</select></div>
        {user.role === "student" && <><div><label className="label" htmlFor="sv">Level</label><input id="sv" className="input" value={f.level} onChange={(e) => setF({ ...f, level: e.target.value })} /></div><div><label className="label" htmlFor="sg">Goals</label><input id="sg" className="input" value={f.goals} onChange={(e) => setF({ ...f, goals: e.target.value })} /></div>
          <label className="flex items-center gap-2 text-sm md:col-span-2"><input type="checkbox" checked={f.show_leaderboard} onChange={(e) => setF({ ...f, show_leaderboard: e.target.checked })} />Show my first name and XP on my class leaderboard</label></>}
        {user.role === "parent" && <div><label className="label" htmlFor="sc">Child's registered email</label><input id="sc" className="input" value={f.child_email} onChange={(e) => setF({ ...f, child_email: e.target.value })} /></div>}</div></Card>
      {user.role === "student" && <><Card title="Skill levels (0-5)"><SkillSliders skills={skills} setSkills={setSkills} /></Card>
        <Card title="Subject marks (%)"><div className="grid gap-3 md:grid-cols-3">{Object.keys(subjects).map((s) => <div key={s}><label className="label" htmlFor={"sub" + s}>{s}</label><input id={"sub" + s} className="input" type="number" min={0} max={100} value={subjects[s]} onChange={(e) => setSubjects({ ...subjects, [s]: +e.target.value })} /></div>)}</div>
          <div className="mt-3 flex gap-2"><input aria-label="New subject" className="input w-56" placeholder="Add subject" value={ns} onChange={(e) => setNs(e.target.value)} /><button className="btn-ghost" disabled={!ns} onClick={() => { setSubjects({ ...subjects, [ns]: 60 }); setNs(""); }}>Add</button></div></Card></>}
      <button className="btn-primary" onClick={save}>Save changes</button>
    </Page>
  );
}
