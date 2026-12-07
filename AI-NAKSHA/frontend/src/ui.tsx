import React, { useEffect, useState } from "react";
import { api } from "./api";
import { Loader2, AlertTriangle } from "lucide-react";
export const Card = ({ children, className = "", title, right }: any) => (
  <section className={"glass p-5 " + className}>
    {(title || right) && <div className="mb-3 flex items-center justify-between gap-2"><h3 className="text-base font-semibold">{title}</h3>{right}</div>}
    {children}
  </section>
);
export const Spinner = () => <div className="flex items-center gap-2 p-6 text-slate-400"><Loader2 className="h-4 w-4 animate-spin" /> Loading...</div>;
export const ErrorBox = ({ msg }: { msg: string }) => <div role="alert" className="flex items-center gap-2 rounded-xl border border-red-400/40 bg-red-500/10 p-3 text-sm text-red-200"><AlertTriangle className="h-4 w-4" />{msg}</div>;
export const Empty = ({ text }: { text: string }) => <div className="rounded-xl border border-dashed border-white/15 p-6 text-center text-sm text-slate-400">{text}</div>;
export const Tag = ({ kind, children }: any) => <span className={"chip " + (kind === "ai" ? "border-violet2 text-violet2" : kind === "demo" ? "border-amber-400 text-amber-300" : "border-cyan2 text-cyan2")}>{children}</span>;
export const Bar = ({ v, color = "#3b82f6" }: { v: number; color?: string }) => <div className="h-2 w-full rounded-full bg-white/10"><div className="h-2 rounded-full" style={{ width: Math.max(0, Math.min(100, v)) + "%", background: color }} /></div>;
export const Stat = ({ label, value, sub }: any) => <div className="glass p-4"><div className="text-xs text-slate-400">{label}</div><div className="font-display text-2xl font-bold text-white">{value}</div>{sub && <div className="text-xs text-slate-500">{sub}</div>}</div>;
export function useApi<T = any>(path: string | null, deps: any[] = []) {
  const [data, setData] = useState<T | null>(null); const [error, setError] = useState(""); const [loading, setLoading] = useState(!!path);
  const load = () => { if (!path) return; setLoading(true); api<T>(path).then((d) => { setData(d); setError(""); }).catch((e) => setError(e.message)).finally(() => setLoading(false)); };
  useEffect(load, [path, ...deps]);
  return { data, error, loading, reload: load, setData };
}
export const Page = ({ title, sub, children }: any) => <div className="space-y-5"><div><h1 className="text-2xl font-bold">{title}</h1>{sub && <p className="text-sm text-slate-400">{sub}</p>}</div>{children}</div>;
export const tooltipStyle = { contentStyle: { background: "#0a1230", border: "1px solid rgba(255,255,255,.15)", borderRadius: 12, color: "#fff" } };
