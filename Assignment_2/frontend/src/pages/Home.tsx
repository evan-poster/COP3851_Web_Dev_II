import { Link } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';

export default function Home() {
  const { user } = useAuth();

  return (
    <div className="min-h-screen bg-gradient-to-br from-indigo-500 to-purple-600 flex items-center justify-center px-4">
      <div className="max-w-4xl w-full text-center">
        <h1 className="text-5xl font-bold text-white mb-6">
          FastAPI Authentication Demo
        </h1>
        <p className="text-xl text-indigo-100 mb-8">
          Secure authentication with FastAPI, Tortoise ORM, Redis sessions, and CSRF protection
        </p>
        
        {user ? (
          <div className="space-y-4">
            <p className="text-lg text-white">
              Welcome back, <span className="font-semibold">{user.email}</span>!
            </p>
            <div className="flex justify-center gap-4">
              <Link
                to="/profile"
                className="px-6 py-3 bg-white text-indigo-600 font-semibold rounded-lg shadow-lg hover:bg-indigo-50 transition"
              >
                Go to Profile
              </Link>
              {user.role === 'admin' && (
                <Link
                  to="/admin"
                  className="px-6 py-3 bg-purple-700 text-white font-semibold rounded-lg shadow-lg hover:bg-purple-800 transition"
                >
                  Admin Dashboard
                </Link>
              )}
            </div>
          </div>
        ) : (
          <div className="flex justify-center gap-4">
            <Link
              to="/login"
              className="px-6 py-3 bg-white text-indigo-600 font-semibold rounded-lg shadow-lg hover:bg-indigo-50 transition"
            >
              Sign In
            </Link>
            <Link
              to="/signup"
              className="px-6 py-3 bg-indigo-700 text-white font-semibold rounded-lg shadow-lg hover:bg-indigo-800 transition"
            >
              Sign Up
            </Link>
          </div>
        )}

        <div className="mt-12 text-indigo-100">
          <h2 className="text-2xl font-semibold mb-4">Features</h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6 text-left">
            <div className="bg-white bg-opacity-10 p-6 rounded-lg backdrop-blur-sm">
              <h3 className="font-semibold text-white mb-2">🔐 Secure Authentication</h3>
              <p className="text-sm">bcrypt password hashing with 72-byte limit enforcement</p>
            </div>
            <div className="bg-white bg-opacity-10 p-6 rounded-lg backdrop-blur-sm">
              <h3 className="font-semibold text-white mb-2">🍪 Session Management</h3>
              <p className="text-sm">Server-side sessions in Redis with automatic TTL rotation</p>
            </div>
            <div className="bg-white bg-opacity-10 p-6 rounded-lg backdrop-blur-sm">
              <h3 className="font-semibold text-white mb-2">🛡️ CSRF Protection</h3>
              <p className="text-sm">Per-session CSRF tokens with rotation after use</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}