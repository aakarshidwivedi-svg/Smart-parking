import React, { createContext, useContext, useState, useEffect } from 'react';
import { User } from '../types';
import { api } from '../api/client';

interface AuthContextType {
  user: User | null;
  token: string | null;
  login: (emailOrData: any, pass?: string) => Promise<void>;
  register: (data: any) => Promise<void>;
  logout: () => void;
  isAuthenticated: boolean;
  isAdmin: boolean;
  refreshUser: () => Promise<void>;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<User | null>(() => {
    const saved = localStorage.getItem('parkflow_user');
    return saved ? JSON.parse(saved) : null;
  });
  const [token, setToken] = useState<string | null>(() => localStorage.getItem('parkflow_token'));

  useEffect(() => {
    if (token && !user) {
      api.getMe()
        .then(u => {
          setUser(u);
          localStorage.setItem('parkflow_user', JSON.stringify(u));
        })
        .catch(() => logout());
    }
  }, [token]);

  const login = async (emailOrData: any, pass?: string) => {
    const credentials = typeof emailOrData === 'string' ? { email: emailOrData, password: pass } : emailOrData;
    const res = await api.login(credentials);
    setToken(res.access_token);
    setUser(res.user);
    localStorage.setItem('parkflow_token', res.access_token);
    localStorage.setItem('parkflow_user', JSON.stringify(res.user));
  };

  const register = async (userData: any) => {
    const res = await api.register(userData);
    setToken(res.access_token);
    setUser(res.user);
    localStorage.setItem('parkflow_token', res.access_token);
    localStorage.setItem('parkflow_user', JSON.stringify(res.user));
  };

  const logout = () => {
    setToken(null);
    setUser(null);
    localStorage.removeItem('parkflow_token');
    localStorage.removeItem('parkflow_user');
  };

  const refreshUser = async () => {
    if (token) {
      const u = await api.getMe();
      setUser(u);
      localStorage.setItem('parkflow_user', JSON.stringify(u));
    }
  };

  return (
    <AuthContext.Provider value={{
      user,
      token,
      login,
      register,
      logout,
      isAuthenticated: !!token,
      isAdmin: user?.role === 'admin',
      refreshUser
    }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) throw new Error('useAuth must be used within an AuthProvider');
  return context;
};
