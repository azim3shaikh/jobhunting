'use client';

import { createContext, useContext, useEffect, useState, ReactNode } from 'react';
import { UserResponse, TokenPair } from '@/types/api';
import { getAccessToken, getRefreshToken, setTokens, clearTokens } from '@/lib/api';
import { authApi } from '@/lib/api';

interface AuthContextType {
  user: UserResponse | null;
  tokens: TokenPair | null;
  isLoading: boolean;
  isAuthenticated: boolean;
  login: (email: string, password: string) => Promise<void>;
  register: (email: string, password: string, fullName: string) => Promise<void>;
  logout: () => Promise<void>;
  refreshUser: () => Promise<void>;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<UserResponse | null>(null);
  const [tokens, setTokensState] = useState<TokenPair | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  const isAuthenticated = !!user && !!tokens;

  // Initialize auth on mount
  useEffect(() => {
    const initAuth = async () => {
      const access = getAccessToken();
      const refresh = getRefreshToken();

      if (access && refresh) {
        setTokensState({ access_token: access, refresh_token: refresh, token_type: 'bearer' });
        try {
          const response = await authApi.me();
          setUser(response.data);
        } catch {
          clearTokens();
        }
      }
      setIsLoading(false);
    };

    initAuth();
  }, []);

  const login = async (email: string, password: string) => {
    const response = await authApi.login({ email, password });
    const newTokens = response.data;
    setTokens(newTokens.access_token, newTokens.refresh_token);
    setTokensState(newTokens);

    const userResponse = await authApi.me();
    setUser(userResponse.data);
  };

  const register = async (email: string, password: string, fullName: string) => {
    const response = await authApi.register({ email, password, full_name: fullName });
    const newTokens = response.data.tokens;
    setTokens(newTokens.access_token, newTokens.refresh_token);
    setTokensState(newTokens);
    setUser(response.data.user);
  };

  const logout = async () => {
    try {
      await authApi.logout();
    } finally {
      clearTokens();
      setTokensState(null);
      setUser(null);
    }
  };

  const refreshUser = async () => {
    try {
      const response = await authApi.me();
      setUser(response.data);
    } catch {
      await logout();
    }
  };

  return (
    <AuthContext.Provider value={{ user, tokens, isLoading, isAuthenticated, login, register, logout, refreshUser }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
}