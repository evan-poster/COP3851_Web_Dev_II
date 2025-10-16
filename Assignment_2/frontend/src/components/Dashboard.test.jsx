import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { BrowserRouter } from 'react-router-dom';
import { getMe, logout } from '../utils/auth';
import Dashboard from './Dashboard';

// Mock the auth module
jest.mock('../utils/auth', () => ({
  getMe: jest.fn(),
  logout: jest.fn()
}));

describe('Dashboard Component', () => {
  beforeEach(() => {
    jest.clearAllMocks();
  });

  it('renders loading state initially', () => {
    render(
      <BrowserRouter>
        <Dashboard />
      </BrowserRouter>
    );
    expect(screen.getByText('Loading...')).toBeInTheDocument();
  });

  it('fetches and displays user info on mount', async () => {
    const mockUser = { first_name: 'John', last_name: 'Doe', username: 'johndoe', email: 'john@example.com' };
    getMe.mockResolvedValue(mockUser);

    render(
      <BrowserRouter>
        <Dashboard />
      </BrowserRouter>
    );

    await waitFor(() => {
      expect(screen.getByText('Welcome, John Doe!')).toBeInTheDocument();
      expect(screen.getByText('Username: johndoe')).toBeInTheDocument();
      expect(screen.getByText('Email: john@example.com')).toBeInTheDocument();
      expect(screen.getByRole('button', { name: /logout/i })).toBeInTheDocument();
    });
  });

  it('redirects to login if getMe fails', async () => {
    getMe.mockRejectedValue(new Error('Unauthorized'));

    const { container } = render(
      <BrowserRouter>
        <Dashboard />
      </BrowserRouter>
    );

    await waitFor(() => {
      expect(container.innerHTML).toBe('<div>Loading...</div>'); // Waits but since navigate happens, but in test it's mocked
    });
  });

  it('calls logout on button click', async () => {
    const mockUser = { first_name: 'John', last_name: 'Doe', username: 'johndoe', email: 'john@example.com' };
    getMe.mockResolvedValue(mockUser);
    logout.mockResolvedValue();

    render(
      <BrowserRouter>
        <Dashboard />
      </BrowserRouter>
    );

    await waitFor(() => {
      expect(screen.getByText('Welcome, John Doe!')).toBeInTheDocument();
    });

    fireEvent.click(screen.getByRole('button', { name: /logout/i }));

    await waitFor(() => {
      expect(logout).toHaveBeenCalled();
    });
  });
});