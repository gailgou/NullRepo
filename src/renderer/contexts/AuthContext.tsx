import React, { createContext, useContext, useState, useEffect, ReactNode } from 'react';
import { authAPI } from '../services/api';

interface User {
  id: number;
  username: string;
  email: string;
  avatar: string | null;
  bio: string | null;
  created_at: string;
  hobbies?: any[];
}

interface AuthContextType {
  user: User | null;
  token: string | null;
  isAuthenticated: boolean;
  loading: boolean;
  login: (email: string, password: string) => Promise<void>;
  register: (username: string, email: string, password: string) => Promise<void>;
  logout: () => void;
  updateProfile: (data: { username?: string; avatar?: string; bio?: string }) => Promise<void>;
  bindHobby: (hobbyId: number) => Promise<void>;
  unbindHobby: (hobbyId: number) => Promise<void>;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};

interface AuthProviderProps {
  children: ReactNode;
}

export const AuthProvider: React.FC<AuthProviderProps> = ({ children }) => {
  const [user, setUser] = useState<User | null>(null);
  const [token, setToken] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const storedToken = localStorage.getItem('token');
    const storedUser = localStorage.getItem('user');

    if (storedToken && storedUser) {
      setToken(storedToken);
      setUser(JSON.parse(storedUser));
      loadProfile();
    } else {
      setLoading(false);
    }
  }, []);

  const loadProfile = async () => {
    try {
      const response = await authAPI.getProfile();
      if (response.data.success) {
        const userData = response.data.data;
        setUser(userData);
        localStorage.setItem('user', JSON.stringify(userData));
      }
    } catch (error) {
      console.error('加载用户信息失败:', error);
      logout();
    } finally {
      setLoading(false);
    }
  };

  const login = async (email: string, password: string) => {
    const response = await authAPI.login({ email, password });
    if (response.data.success) {
      const { token, ...userData } = response.data.data;
      setToken(token);
      setUser(userData);
      localStorage.setItem('token', token);
      localStorage.setItem('user', JSON.stringify(userData));
    } else {
      throw new Error(response.data.message || '登录失败');
    }
  };

  const register = async (username: string, email: string, password: string) => {
    const response = await authAPI.register({ username, email, password });
    if (response.data.success) {
      const { token, ...userData } = response.data.data;
      setToken(token);
      setUser(userData);
      localStorage.setItem('token', token);
      localStorage.setItem('user', JSON.stringify(userData));
    } else {
      throw new Error(response.data.message || '注册失败');
    }
  };

  const logout = () => {
    setUser(null);
    setToken(null);
    localStorage.removeItem('token');
    localStorage.removeItem('user');
  };

  const updateProfile = async (data: { username?: string; avatar?: string; bio?: string }) => {
    const response = await authAPI.updateProfile(data);
    if (response.data.success) {
      await loadProfile();
    } else {
      throw new Error(response.data.message || '更新失败');
    }
  };

  const bindHobby = async (hobbyId: number) => {
    const response = await authAPI.bindHobby(hobbyId);
    if (response.data.success) {
      await loadProfile();
    } else {
      throw new Error(response.data.message || '绑定失败');
    }
  };

  const unbindHobby = async (hobbyId: number) => {
    const response = await authAPI.unbindHobby(hobbyId);
    if (response.data.success) {
      await loadProfile();
    } else {
      throw new Error(response.data.message || '解绑失败');
    }
  };

  const value: AuthContextType = {
    user,
    token,
    isAuthenticated: !!token && !!user,
    loading,
    login,
    register,
    logout,
    updateProfile,
    bindHobby,
    unbindHobby
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
};
