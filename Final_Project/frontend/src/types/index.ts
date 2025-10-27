// User types
export interface User {
  id: number;
  username: string;
}

// Task types
export interface Task {
  id: number;
  task_description: string;
  parent_task_id: number | null;
  created_at: string;
  user_id: number;
}

// API response types
export interface LoginResponse {
  access_token: string;
  token_type: string;
}

export interface RegisterRequest {
  username: string;
  password_hash: string;
}

export interface LoginRequest {
  username: string;
  password: string;
}

export interface TaskCreateRequest {
  task_description: string;
  parent_task_id: number | null;
}

export interface TaskUpdateRequest {
  task_description: string;
  parent_task_id: number | null;
}

// Auth context types
export interface AuthContextType {
  user: User | null;
  token: string | null;
  isLoading: boolean;
  isAuthenticated: boolean;
  login: (username: string, password: string) => Promise<void>;
  register: (username: string, password: string) => Promise<void>;
  logout: () => void;
  validateToken: () => Promise<boolean>;
}

// Component prop types
export interface ButtonProps {
  variant?: 'primary' | 'secondary' | 'danger';
  size?: 'small' | 'medium' | 'large';
  loading?: boolean;
  disabled?: boolean;
  onClick?: () => void;
  type?: 'button' | 'submit' | 'reset';
  children: React.ReactNode;
}

export interface InputProps {
  type?: 'text' | 'password' | 'email';
  placeholder?: string;
  value: string;
  onChange: (value: string) => void;
  error?: string;
  disabled?: boolean;
  required?: boolean;
}

export interface CardProps {
  children: React.ReactNode;
  className?: string;
}

// Task tree type for hierarchical display
export interface TaskTreeNode extends Task {
  subtasks?: TaskTreeNode[];
}