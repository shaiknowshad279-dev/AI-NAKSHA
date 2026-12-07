import React, { useState } from "react";
import { Routes, Route, Navigate, NavLink, Outlet, Link } from "react-router-dom";
import { LayoutDashboard, Compass, CalendarCheck, Bot, Target, Radar, Lightbulb, FileText, Mic, GraduationCap, BookOpen, Settings as Cog, Users, ShieldCheck, Heart, LogOut, Menu, X } from "lucide-react";
import { useAuth } from "./auth";
import { tr } from "./i18n";
import { Spinner } from "./ui";
import { Landing, Login, Register, Forgot } from "./pages/Auth";
import { Dashboard, Careers, Planner } from "./pages/Student1";
import { Copilot, SkillGap, FutureRadar, Projects, Resume, Interview, Exams, Resources } from "./pages/Student2";
import { Teacher, Parent, Admin, SettingsPage, Onboarding } from "./pages/Portals";

const NAV: Record<string, [string, string, any][]> = {
  student: [["dashboard", "dashboard", LayoutDashboard], ["careers", "careers", Compass], ["planner", "planner", CalendarCheck], ["copilot", "copilot", Bot], ["skillgap", "skillgap", Target], ["radar", "radar", Radar],
    ["projects", "projects", Lightbulb], ["resume", "resume", FileText], ["interview", "interview", Mic], ["exams", "exams", GraduationCap], ["resources", "resources", BookOpen]],
  teacher: [["teacher", "teacher", Users]], parent: [["parent", "parent", Heart]], admin: [["admin", "admin", ShieldCheck], ["teacher", "teacher", Users]],
};
const HOME: Record<string, string> = { student: "dashboard", teacher: "teacher", parent: "parent", admin: "admin" };

function Shell() {
  const { user, loading, logout } = useAuth(); const [open, setOpen] = useState(false);
  if (loading) return <Spinner />;
  if (!user) return <Navigate to="/login" replace />;
  const items = [...NAV[user.role], ["settings", "settings", Cog] as [string, string, any]];
  return (
    <div className="flex min-h-screen">
      <aside className={"fixed inset-y-0 left-0 z-30 w-60 transform border-r border-white/10 bg-navy-900/95 p-4 backdrop-blur-xl transition md:static md:translate-x-0 " + (open ? "translate-x-0" : "-translate-x-full")}>
        <div className="mb-6 flex items-center justify-between"><Link to="/" className="font-display text-xl font-extrabold text-white">AI <span className="text-cyan2">NAKSHA</span></Link><button className="md:hidden" aria-label="Close menu" onClick={() => setOpen(false)}><X /></button></div>
        <nav className="space-y-1">{items.map(([path, key, Icon]) => (
          <NavLink key={path} to={"/app/" + path} onClick={() => setOpen(false)} className={({ isActive }) => "flex items-center gap-3 rounded-xl px-3 py-2 text-sm " + (isActive ? "bg-gradient-to-r from-electric/30 to-violet2/30 text-white" : "text-slate-400 hover:bg-white/5")}><Icon className="h-4 w-4" />{tr(user.lang, key)}</NavLink>))}
        </nav>
        <button onClick={logout} className="btn-ghost mt-6 w-full"><LogOut className="h-4 w-4" />{tr(user.lang, "logout")}</button>
      </aside>
      <div className="flex-1 overflow-x-hidden">
        <header className="flex items-center justify-between border-b border-white/10 px-4 py-3 md:px-8">
          <button className="md:hidden" aria-label="Open menu" onClick={() => setOpen(true)}><Menu /></button>
          <div className="text-sm text-slate-400">{tr(user.lang, "welcome")}, <span className="text-white">{user.name}</span> <span className="chip ml-2">{user.role}</span></div>
        </header>
        <main className="p-4 md:p-8"><Outlet /></main>
      </div>
    </div>
  );
}
function Home() { const { user } = useAuth(); if (!user) return null; if (user.role === "student" && !user.onboarded) return <Navigate to="/app/onboarding" replace />; return <Navigate to={"/app/" + HOME[user.role]} replace />; }

export default function App() {
  return (
    <Routes>
      <Route path="/" element={<Landing />} /><Route path="/login" element={<Login />} /><Route path="/register" element={<Register />} /><Route path="/forgot" element={<Forgot />} />
      <Route path="/app" element={<Shell />}>
        <Route index element={<Home />} />
        <Route path="onboarding" element={<Onboarding />} /><Route path="dashboard" element={<Dashboard />} /><Route path="careers" element={<Careers />} />
        <Route path="planner" element={<Planner />} /><Route path="copilot" element={<Copilot />} /><Route path="skillgap" element={<SkillGap />} /><Route path="radar" element={<FutureRadar />} />
        <Route path="projects" element={<Projects />} /><Route path="resume" element={<Resume />} /><Route path="interview" element={<Interview />} /><Route path="exams" element={<Exams />} />
        <Route path="resources" element={<Resources />} /><Route path="teacher" element={<Teacher />} /><Route path="parent" element={<Parent />} /><Route path="admin" element={<Admin />} />
        <Route path="settings" element={<SettingsPage />} />
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
