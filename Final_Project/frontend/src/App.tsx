import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import axios from 'axios';
import './App.css';

// Types
interface Task {
  id: number;
  task_description: string;
  parent_task_id: number | null;
  created_at: string;
}

interface User {
  username: string;
}

// API base URL
const API_BASE_URL = 'http://localhost:8010';

// Auth context
const AuthContext = React.createContext<{
  user: User | null;
  token: string | null;
  login: (username: string, password: string) => Promise<void>;
  logout: () => void;
}>({
  user: null,
  token: null,
  login: async () => {},
  logout: () => {},
});

function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [token, setToken] = useState<string | null>(localStorage.getItem('token'));

  useEffect(() => {
    if (token) {
      axios.defaults.headers.common['Authorization'] = `Bearer ${token}`;
    } else {
      delete axios.defaults.headers.common['Authorization'];
    }
  }, [token]);

  const login = async (username: string, password: string) => {
    const response = await axios.post(`${API_BASE_URL}/login`, { username, password });
    const { access_token } = response.data;
    setToken(access_token);
    localStorage.setItem('token', access_token);
    setUser({ username });
  };

  const logout = () => {
    setToken(null);
    setUser(null);
    localStorage.removeItem('token');
  };

  return (
    <AuthContext.Provider value={{ user, token, login, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

// Login component
function Login() {
  const [isLogin, setIsLogin] = useState(true);
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const { login } = React.useContext(AuthContext);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      if (isLogin) {
        await login(username, password);
      } else {
        // Register
        await axios.post(`${API_BASE_URL}/register`, {
          username,
          password_hash: password, // Note: frontend sends as password_hash
        });
        alert('Registration successful! Please login.');
        setIsLogin(true);
      }
    } catch (error: any) {
      alert(isLogin ? 'Login failed' : 'Registration failed');
    }
  };

  return (
    <div className="login">
      <h2>{isLogin ? 'Login' : 'Register'}</h2>
      <form onSubmit={handleSubmit}>
        <input
          type="text"
          placeholder="Username"
          value={username}
          onChange={(e) => setUsername(e.target.value)}
          required
        />
        <input
          type="password"
          placeholder="Password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          required
        />
        <button type="submit">{isLogin ? 'Login' : 'Register'}</button>
      </form>
      <p>
        {isLogin ? "Don't have an account?" : "Already have an account?"}
        <button
          type="button"
          onClick={() => setIsLogin(!isLogin)}
          className="link-button"
        >
          {isLogin ? 'Register' : 'Login'}
        </button>
      </p>
    </div>
  );
}

// Main app layout with tabs
function AppLayout() {
  const { user, logout } = React.useContext(AuthContext);
  const [activeTab, setActiveTab] = useState('capture');

  if (!user) {
    return <Navigate to="/login" />;
  }

  return (
    <div className="app">
      <header>
        <h1>Laser Tasks</h1>
        <div className="user-info">
          <span>Welcome, {user.username}</span>
          <button onClick={logout}>Logout</button>
        </div>
      </header>
      <nav>
        <button
          className={activeTab === 'capture' ? 'active' : ''}
          onClick={() => setActiveTab('capture')}
        >
          Capture
        </button>
        <button
          className={activeTab === 'plan' ? 'active' : ''}
          onClick={() => setActiveTab('plan')}
        >
          Plan
        </button>
        <button
          className={activeTab === 'execute' ? 'active' : ''}
          onClick={() => setActiveTab('execute')}
        >
          Execute
        </button>
      </nav>
      <main>
        {activeTab === 'capture' && <TaskCapture />}
        {activeTab === 'plan' && <TaskPlan />}
        {activeTab === 'execute' && <TaskExecute />}
      </main>
    </div>
  );
}

// Task Capture component
function TaskCapture() {
  const [tasks, setTasks] = useState<Task[]>([]);
  const [newTask, setNewTask] = useState('');

  useEffect(() => {
    fetchTasks();
  }, []);

  const fetchTasks = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/tasks`);
      setTasks(response.data);
    } catch (error) {
      console.error('Failed to fetch tasks', error);
    }
  };

  const createTask = async () => {
    if (!newTask.trim()) return;
    try {
      await axios.post(`${API_BASE_URL}/tasks`, {
        task_description: newTask,
        parent_task_id: null,
      });
      setNewTask('');
      fetchTasks();
    } catch (error) {
      console.error('Failed to create task', error);
    }
  };

  const deleteTask = async (id: number) => {
    try {
      await axios.delete(`${API_BASE_URL}/tasks/${id}`);
      fetchTasks();
    } catch (error) {
      console.error('Failed to delete task', error);
    }
  };

  return (
    <div className="task-capture">
      <h2>Capture Tasks</h2>
      <div className="task-form">
        <input
          type="text"
          placeholder="Enter new task"
          value={newTask}
          onChange={(e) => setNewTask(e.target.value)}
        />
        <button onClick={createTask}>Add Task</button>
      </div>
      <ul className="task-list">
        {tasks.map((task) => (
          <li key={task.id}>
            {task.task_description}
            <button onClick={() => deleteTask(task.id)}>Delete</button>
          </li>
        ))}
      </ul>
    </div>
  );
}

// Task Plan component
function TaskPlan() {
  const [tasks, setTasks] = useState<Task[]>([]);
  const [editingTask, setEditingTask] = useState<Task | null>(null);

  useEffect(() => {
    fetchTasks();
  }, []);

  const fetchTasks = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/tasks`);
      setTasks(response.data);
    } catch (error) {
      console.error('Failed to fetch tasks', error);
    }
  };

  const updateTask = async (task: Task, parentId: number | null) => {
    try {
      await axios.put(`${API_BASE_URL}/tasks/${task.id}`, {
        task_description: task.task_description,
        parent_task_id: parentId,
      });
      fetchTasks();
      setEditingTask(null);
    } catch (error) {
      console.error('Failed to update task', error);
    }
  };

  const buildTaskTree = (tasks: Task[], parentId: number | null = null): Task[] => {
    return tasks
      .filter(task => task.parent_task_id === parentId)
      .map(task => ({
        ...task,
        subtasks: buildTaskTree(tasks, task.id)
      }));
  };

  const renderTaskTree = (taskTree: any[], level = 0) => {
    return taskTree.map(task => (
      <li key={task.id} style={{ marginLeft: `${level * 20}px` }}>
        <div className="task-item">
          {editingTask?.id === task.id ? (
            <div className="task-edit">
              <input
                type="text"
                value={editingTask.task_description}
                onChange={(e) => setEditingTask(editingTask ? { ...editingTask, task_description: e.target.value } : null)}
              />
              <select
                value={editingTask.parent_task_id || ''}
                onChange={(e) => setEditingTask(editingTask ? { ...editingTask, parent_task_id: e.target.value ? parseInt(e.target.value) : null } : null)}
              >
                <option value="">No parent</option>
                {tasks.filter(t => t.id !== task.id).map(t => (
                  <option key={t.id} value={t.id}>{t.task_description}</option>
                ))}
              </select>
              <button onClick={() => editingTask && updateTask(editingTask, editingTask.parent_task_id)}>Save</button>
              <button onClick={() => setEditingTask(null)}>Cancel</button>
            </div>
          ) : (
            <div className="task-display">
              <span>{task.task_description}</span>
              <button onClick={() => setEditingTask(task)}>Edit</button>
            </div>
          )}
        </div>
        {task.subtasks && task.subtasks.length > 0 && (
          <ul>{renderTaskTree(task.subtasks, level + 1)}</ul>
        )}
      </li>
    ));
  };

  const taskTree = buildTaskTree(tasks);

  return (
    <div className="task-plan">
      <h2>Plan Tasks</h2>
      <p>Organize your tasks hierarchically by editing parent relationships.</p>
      <ul className="task-tree">
        {renderTaskTree(taskTree)}
      </ul>
    </div>
  );
}

// Task Execute component
function TaskExecute() {
  const [tasks, setTasks] = useState<Task[]>([]);

  useEffect(() => {
    fetchTasks();
  }, []);

  const fetchTasks = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/tasks`);
      setTasks(response.data);
    } catch (error) {
      console.error('Failed to fetch tasks', error);
    }
  };

  const completeTask = async (taskId: number) => {
    try {
      await axios.delete(`${API_BASE_URL}/tasks/${taskId}`);
      fetchTasks();
    } catch (error) {
      console.error('Failed to complete task', error);
    }
  };

  return (
    <div className="task-execute">
      <h2>Execute Tasks</h2>
      <p>Focus on completing your tasks. Click "Complete" to remove finished tasks.</p>
      <ul className="task-list">
        {tasks.map((task) => (
          <li key={task.id}>
            <div className="task-content">
              <span>{task.task_description}</span>
              <button onClick={() => completeTask(task.id)}>Complete</button>
            </div>
          </li>
        ))}
      </ul>
      {tasks.length === 0 && (
        <p className="no-tasks">No tasks to execute. Create some tasks in Capture mode!</p>
      )}
    </div>
  );
}

function App() {
  return (
    <AuthProvider>
      <Router>
        <Routes>
          <Route path="/login" element={<Login />} />
          <Route path="/" element={<AppLayout />} />
        </Routes>
      </Router>
    </AuthProvider>
  );
}

export default App;
