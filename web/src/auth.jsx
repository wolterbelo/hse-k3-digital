import { createContext, useContext, useEffect, useState } from "react";
import { login as apiLogin, logout as apiLogout, savedUser } from "./api";

const AuthContext = createContext(null);

// Peran yang boleh mengelola data K3 (sama dengan backend apps/core/permissions.py)
export const HSE_ROLES = ["PENGAWAS", "HSE_OFFICER", "ADMIN"];
export const VIEW_ALL_ROLES = [...HSE_ROLES, "MANAJEMEN"];

export function AuthProvider({ children }) {
  const [user, setUser] = useState(savedUser());

  useEffect(() => {
    const onLogout = () => setUser(null);
    window.addEventListener("hse:logout", onLogout);
    return () => window.removeEventListener("hse:logout", onLogout);
  }, []);

  const value = {
    user,
    isHSE: !!user && HSE_ROLES.includes(user.role),
    canViewAll: !!user && VIEW_ALL_ROLES.includes(user.role),
    async login(u, p) {
      setUser(await apiLogin(u, p));
    },
    logout() {
      apiLogout();
      setUser(null);
    },
  };
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export const useAuth = () => useContext(AuthContext);
