import React, { createContext, useState, useEffect, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import { authService } from '../services/authService';
import type { AuthContextType, User } from '../types';

export const AuthContext = createContext<AuthContextType>({
  user: null,
  token: null,
  isLoading: true,
  isAuthenticated: false,
  login: async () => {},
  register: async () => {},
  logout: () => {},
  validateToken: async () => false,
});

interface AuthProviderProps {
  children: React.ReactNode;
}

export function AuthProvider({ children }: AuthProviderProps) {
  const [user, setUser] = useState<User | null>(null);
  const [token, setToken] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const navigate = useNavigate();

  // Validate token on mount
  useEffect(() => {
    const initAuth = async () => {
      const storedToken = authService.getToken();
      if (storedToken) {
        setToken(storedToken);
        const isValid = await authService.validateToken();
        if (isValid) {
          // Token is valid, we're authenticated
          // Note: We don't have user info from token validation,
          // but we know we're authenticated
          setUser({ id: 0, username: 'User' }); // Placeholder
        } else {
          // Token is invalid, clear it
          authService.removeToken();
          setToken(null);
        }
      }
      setIsLoading(false);
    };

    initAuth();
  }, []);

  const login = useCallback(async (username: string, password: string) => {
    try {
      const response = await authService.login(username, password);
      const { access_token } = response;
      
      authService.setToken(access_token);
      setToken(access_token);
      setUser({ id: 0, username }); // We don't get user ID from login response
      
      // Navigate to main app after successful login
      navigate('/capture');
    } catch (error) {
      console.error('Login failed:', error);
      throw error;
    }
  }, [navigate]);

  const register = useCallback(async (username: string, password: string) => {
    try {
      await authService.register(username, password);
      // After successful registration, automatically log in
      await login(username, password);
    } catch (error) {
      console.error('Registration failed:', error);
      throw error;
    }
  }, [login]);

  const logout = useCallback(() => {
    authService.removeToken();
    setToken(null);
    setUser(null);
    navigate('/login');
  }, [navigate]);

  const validateToken = useCallback(async (): Promise<boolean> => {
    if (!token) return false;
    const isValid = await authService.validateToken();
    if (!isValid) {
      logout();
    }
    return isValid;
  }, [token, logout]);

  const value: AuthContextType = {
    user,
    token,
    isLoading,
    isAuthenticated: !!token && !!user,
    login,
    register,
    logout,
    validateToken,
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

// Custom hook for using auth context
export function useAuth() {
  const context = React.useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
}