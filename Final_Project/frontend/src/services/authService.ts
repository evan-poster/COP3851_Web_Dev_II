import api from './api';
import type { LoginResponse, LoginRequest, RegisterRequest, User } from '../types';

export const authService = {
  /**
   * Login user and return access token
   */
  async login(username: string, password: string): Promise<LoginResponse> {
    const response = await api.post<LoginResponse>('/login', {
      username,
      password,
    } as LoginRequest);
    return response.data;
  },

  /**
   * Register new user
   */
  async register(username: string, password: string): Promise<void> {
    await api.post('/register', {
      username,
      password_hash: password, // Backend expects password_hash field
    } as RegisterRequest);
  },

  /**
   * Validate current token by making a test request
   */
  async validateToken(): Promise<boolean> {
    try {
      await api.get('/tasks');
      return true;
    } catch (error) {
      return false;
    }
  },

  /**
   * Store token in localStorage
   */
  setToken(token: string): void {
    localStorage.setItem('token', token);
  },

  /**
   * Get token from localStorage
   */
  getToken(): string | null {
    return localStorage.getItem('token');
  },

  /**
   * Remove token from localStorage
   */
  removeToken(): void {
    localStorage.removeItem('token');
  },
};