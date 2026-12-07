import React, { createContext, useContext, useEffect, useState } from "react";
import { api, getToken } from "./api";
type Ctx = { user: any; loading: boolean; setSession: (token: string, user: any) => void; logout: () => void; refresh: () => Promise<void> };
const A = createContext<Ctx>(null as any);
export const useAuth = () => useContext(A);
export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<any>(null); const [loading, setLoading] = useState(!!getToken());
  const refresh = async () => { try { setUser(await api("/me")); } catch { setUser(null); } setLoading(false); };
  useEffect(() => { if (getToken()) refresh(); }, []);
  const setSession = (t: string, u: any) => { localStorage.setItem("naksha_token", t); setUser(u); };
  const logout = () => { localStorage.removeItem("naksha_token"); setUser(null); window.location.href = "/"; };
  return <A.Provider value={{ user, loading, setSession, logout, refresh }}>{children}</A.Provider>;
}
