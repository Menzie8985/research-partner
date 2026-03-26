import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useState,
  type ReactNode,
} from "react";
import { api, getToken, setToken } from "../api/client";

export type Gamification = {
  visible: boolean;
  xp?: number | null;
  level?: number | null;
  habit_streak_days?: number | null;
};

export type UserMe = {
  id: string;
  email: string;
  preferences: {
    ui_theme: "academic" | "companion";
    gamification_mode: "off" | "streak_only" | "light_partner";
    feed_keywords: string[];
    feed_max_results: number;
    gamification: Gamification;
  };
};

type AuthState = {
  user: UserMe | null;
  loading: boolean;
  refreshMe: () => Promise<void>;
  logout: () => void;
  setUser: (u: UserMe | null) => void;
};

const Ctx = createContext<AuthState | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<UserMe | null>(null);
  const [loading, setLoading] = useState(true);

  const refreshMe = useCallback(async () => {
    if (!getToken()) {
      setUser(null);
      setLoading(false);
      return;
    }
    try {
      const me = await api<UserMe>("/me");
      setUser(me);
      document.documentElement.dataset.ui = me.preferences.ui_theme;
    } catch {
      setUser(null);
      setToken(null);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    refreshMe();
  }, [refreshMe]);

  const logout = useCallback(() => {
    setToken(null);
    setUser(null);
  }, []);

  return (
    <Ctx.Provider value={{ user, loading, refreshMe, logout, setUser }}>
      {children}
    </Ctx.Provider>
  );
}

export function useAuth() {
  const v = useContext(Ctx);
  if (!v) throw new Error("useAuth outside provider");
  return v;
}
