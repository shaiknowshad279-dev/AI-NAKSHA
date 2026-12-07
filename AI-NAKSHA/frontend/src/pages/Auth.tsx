import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Compass, CalendarCheck, Bot, Target, Radar, Mic } from "lucide-react";
import { api } from "../api";
import { useAuth } from "../auth";
import { ErrorBox } from "../ui";

export function Landing() {
  const feats: [any, string, string][] = [[Compass, "Career matches you can explain", "See exactly why each career fits: interests, skills and marks."], [CalendarCheck, "A study plan that adapts", "Missed a day? One tap reschedules it."], [Bot, "Learning copilot", "Explanations, MCQs, flashcards and Java / C++ code help in English, Hindi and Telugu."],
    [Target, "Skill gap analyzer", "Know what to learn next and for how long."], [Radar, "Future career radar", "Emerging careers and human skills that matter with AI."], [Mic, "Mock interviews", "Practice and get feedback on clarity."]];
  return (
    <div className="mx-auto max-w-6xl px-5 py-8">
      <nav className="flex items-center justify-between"><div className="font-display text-xl font-extrabold text-white">AI <span className="text-cyan2">NAKSHA</span></div><div className="flex gap-2"><Link className="btn-ghost" to="/login">Log in</Link><Link className="btn-primary" to="/register">Create account</Link></div></nav>
      <header className="py-20">
        <h1 className="max-w-3xl text-4xl font-extrabold leading-tight md:text-6xl">Find the career that fits you, then plan every study day to reach it.</h1>
        <p className="mt-5 max-w-xl text-lg text-slate-400">One Platform. Every Student. Every Career. Every Dream.</p>
        <div className="mt-8 flex flex-wrap gap-3"><Link className="btn-primary" to="/register">Start free</Link><Link className="btn-ghost" to="/login">Try a demo account</Link></div>
      </header>
      <div className="grid gap-4 md:grid-cols-3">{feats.map(([I, t, d]) => <div key={t} className="glass p-5"><I className="mb-3 h-6 w-6 text-cyan2" /><h3 className="font-semibold">{t}</h3><p className="mt-1 text-sm text-slate-400">{d}</p></div>)}</div>
      <p className="mt-10 text-xs text-slate-500">Salary ranges and radar charts use illustrative data. AI answers run in demo mode until an API key is added.</p>
    </div>
  );
}

function Frame({ title, children }: any) {
  return <div className="flex min-h-screen items-center justify-center p-5"><div className="glass w-full max-w-md p-7"><Link to="/" className="font-display text-lg font-extrabold text-white">AI <span className="text-cyan2">NAKSHA</span></Link><h1 className="mb-5 mt-3 text-2xl font-bold">{title}</h1>{children}</div></div>;
}
const DEMOS = [["Student A (Class 10)", "student.a@naksha.demo"], ["Student B (Inter MPC)", "student.b@naksha.demo"], ["Student C (CSE AI&ML)", "student.c@naksha.demo"], ["Teacher", "teacher@naksha.demo"], ["Parent", "parent@naksha.demo"], ["Admin", "admin@naksha.demo"]];

export function Login() {
  const [email, setEmail] = useState(""); const [password, setPw] = useState(""); const [err, setErr] = useState(""); const [busy, setBusy] = useState(false);
  const { setSession } = useAuth(); const nav = useNavigate();
  const submit = async (e: React.FormEvent) => { e.preventDefault(); setBusy(true); setErr("");
    try { const r = await api("/auth/login", { method: "POST", body: { email, password } }); setSession(r.token, r.user); nav("/app"); } catch (x: any) { setErr(x.message); } setBusy(false); };
  return (
    <Frame title="Log in">
      <form onSubmit={submit} className="space-y-3">
        {err && <ErrorBox msg={err} />}
        <div><label className="label" htmlFor="e">Email</label><input id="e" className="input" type="email" required value={email} onChange={(e) => setEmail(e.target.value)} /></div>
        <div><label className="label" htmlFor="p">Password</label><input id="p" className="input" type="password" required value={password} onChange={(e) => setPw(e.target.value)} /></div>
        <button className="btn-primary w-full" disabled={busy}>{busy ? "Logging in..." : "Log in"}</button>
        <div className="flex justify-between text-sm"><Link className="text-cyan2" to="/forgot">Forgot password?</Link><Link className="text-cyan2" to="/register">Create account</Link></div>
      </form>
      <div className="mt-6 border-t border-white/10 pt-4"><p className="mb-2 text-xs text-slate-400">Demo accounts (password: Demo@123)</p>
        <div className="flex flex-wrap gap-2">{DEMOS.map(([n, m]) => <button key={m} type="button" className="chip hover:bg-white/10" onClick={() => { setEmail(m); setPw("Demo@123"); }}>{n}</button>)}</div></div>
    </Frame>
  );
}

export function Register() {
  const [f, setF] = useState({ name: "", email: "", password: "", role: "student", level: "Class 10", child_email: "" }); const [err, setErr] = useState(""); const [busy, setBusy] = useState(false);
  const { setSession } = useAuth(); const nav = useNavigate(); const set = (k: string) => (e: any) => setF({ ...f, [k]: e.target.value });
  const submit = async (e: React.FormEvent) => { e.preventDefault(); setBusy(true); setErr("");
    try { const r = await api("/auth/register", { method: "POST", body: f }); setSession(r.token, r.user); nav("/app"); } catch (x: any) { setErr(x.message); } setBusy(false); };
  return (
    <Frame title="Create your account">
      <form onSubmit={submit} className="space-y-3">
        {err && <ErrorBox msg={err} />}
        <div><label className="label" htmlFor="n">Full name</label><input id="n" className="input" required minLength={2} value={f.name} onChange={set("name")} /></div>
        <div><label className="label" htmlFor="em">Email</label><input id="em" className="input" type="email" required value={f.email} onChange={set("email")} /></div>
        <div><label className="label" htmlFor="pw">Password (8+ characters)</label><input id="pw" className="input" type="password" required minLength={8} value={f.password} onChange={set("password")} /></div>
        <div><label className="label" htmlFor="r">I am a</label><select id="r" className="input" value={f.role} onChange={set("role")}><option value="student">Student</option><option value="teacher">Teacher</option><option value="parent">Parent</option></select></div>
        {f.role === "student" && <div><label className="label" htmlFor="l">Current level</label><select id="l" className="input" value={f.level} onChange={set("level")}>{["Class 6", "Class 7", "Class 8", "Class 9", "Class 10", "Intermediate (MPC)", "Intermediate (BiPC)", "Diploma", "Undergraduate", "Postgraduate", "Competitive exam aspirant"].map((x) => <option key={x}>{x}</option>)}</select></div>}
        {f.role === "parent" && <div><label className="label" htmlFor="c">Your child's registered email</label><input id="c" className="input" type="email" value={f.child_email} onChange={set("child_email")} /></div>}
        <button className="btn-primary w-full" disabled={busy}>{busy ? "Creating..." : "Create account"}</button>
        <p className="text-center text-sm">Already registered? <Link className="text-cyan2" to="/login">Log in</Link></p>
      </form>
    </Frame>
  );
}

export function Forgot() {
  const [email, setEmail] = useState(""); const [token, setToken] = useState(""); const [pw, setPw] = useState(""); const [msg, setMsg] = useState(""); const [err, setErr] = useState(""); const [stage, setStage] = useState(1);
  const ask = async (e: React.FormEvent) => { e.preventDefault(); setErr(""); try { const r = await api("/auth/forgot", { method: "POST", body: { email } }); setMsg(r.message + (r.demo_reset_token ? " (Demo mode: no email server, so your code is filled in for you.)" : "")); if (r.demo_reset_token) setToken(r.demo_reset_token); setStage(2); } catch (x: any) { setErr(x.message); } };
  const reset = async (e: React.FormEvent) => { e.preventDefault(); setErr(""); try { const r = await api("/auth/reset", { method: "POST", body: { token, password: pw } }); setMsg(r.message); setStage(3); } catch (x: any) { setErr(x.message); } };
  return (
    <Frame title="Reset password">
      {err && <ErrorBox msg={err} />}{msg && <p className="mb-3 text-sm text-cyan2">{msg}</p>}
      {stage === 1 && <form onSubmit={ask} className="space-y-3"><label className="label" htmlFor="fe">Email</label><input id="fe" className="input" type="email" required value={email} onChange={(e) => setEmail(e.target.value)} /><button className="btn-primary w-full">Get reset code</button></form>}
      {stage === 2 && <form onSubmit={reset} className="space-y-3"><label className="label" htmlFor="tk">Reset code</label><input id="tk" className="input" required value={token} onChange={(e) => setToken(e.target.value)} /><label className="label" htmlFor="np">New password (8+ characters)</label><input id="np" className="input" type="password" required minLength={8} value={pw} onChange={(e) => setPw(e.target.value)} /><button className="btn-primary w-full">Save new password</button></form>}
      {stage === 3 && <Link className="btn-primary w-full" to="/login">Go to log in</Link>}
    </Frame>
  );
}
