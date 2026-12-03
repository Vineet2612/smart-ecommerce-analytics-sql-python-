import {
  createContext,
  useContext,
  useEffect,
  useState,
  type ReactNode,
} from "react";
import { useQueryClient } from "@tanstack/react-query";
import { post, refresh, setToken } from "../api/client";
import type { Token, User } from "../types";
interface Auth {
  user: User | null;
  ready: boolean;
  accept: (data: Token) => void;
  logout: () => Promise<void>;
}
const Context = createContext<Auth | null>(null);
export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [ready, setReady] = useState(false);
  const cache = useQueryClient();
  useEffect(() => {
    let live = true;
    refresh()
      .then((data) => {
        if (live) setUser(data.user);
      })
      .catch(() => {})
      .finally(() => {
        if (live) setReady(true);
      });
    return () => {
      live = false;
    };
  }, []);
  function accept(data: Token) {
    cache.clear();
    setToken(data.access_token);
    setUser(data.user);
  }
  async function logout() {
    await post("/auth/logout");
    setToken("");
    setUser(null);
    cache.clear();
  }
  return (
    <Context.Provider value={{ user, ready, accept, logout }}>
      {children}
    </Context.Provider>
  );
}
export function useAuth() {
  const auth = useContext(Context);
  if (!auth) throw new Error("AuthProvider is missing");
  return auth;
}
