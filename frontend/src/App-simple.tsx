import React, { useState } from 'react';
import './index-simple.css';

function App() {
  const [currentView, setCurrentView] = useState<'login' | 'register' | 'dashboard'>('login');
  const [user, setUser] = useState<any>(null);
  const [formData, setFormData] = useState({
    email: '',
    password: '',
    firstName: '',
    lastName: ''
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setFormData(prev => ({
      ...prev,
      [e.target.name]: e.target.value
    }));
  };

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    try {
      const response = await fetch('http://localhost:8000/api/v1/auth/login', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          email: formData.email,
          password: formData.password
        })
      });

      if (response.ok) {
        const data = await response.json();
        localStorage.setItem('access_token', data.access_token);
        
        // Get user data
        const userResponse = await fetch('http://localhost:8000/api/v1/auth/me', {
          headers: {
            'Authorization': `Bearer ${data.access_token}`
          }
        });
        
        if (userResponse.ok) {
          const userData = await userResponse.json();
          setUser(userData);
          setCurrentView('dashboard');
        }
      } else {
        const errorData = await response.json();
        setError(errorData.detail || 'Login failed');
      }
    } catch (err) {
      setError('Connection failed. Make sure the backend is running.');
    } finally {
      setLoading(false);
    }
  };

  const handleRegister = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    try {
      const response = await fetch('http://localhost:8000/api/v1/auth/register', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          email: formData.email,
          password: formData.password,
          first_name: formData.firstName,
          last_name: formData.lastName
        })
      });

      if (response.ok) {
        // Auto-login after registration
        await handleLogin(e);
      } else {
        const errorData = await response.json();
        setError(errorData.detail || 'Registration failed');
      }
    } catch (err) {
      setError('Connection failed. Make sure the backend is running.');
    } finally {
      setLoading(false);
    }
  };

  const handleLogout = () => {
    localStorage.removeItem('access_token');
    setUser(null);
    setCurrentView('login');
    setFormData({ email: '', password: '', firstName: '', lastName: '' });
  };

  if (currentView === 'dashboard' && user) {
    return (
      <div className="container">
        <div className="card">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '24px' }}>
            <h1>🚀 Oyi Lead Generator Dashboard</h1>
            <button className="btn btn-outline" onClick={handleLogout}>
              Logout
            </button>
          </div>
          
          <div className="alert alert-success">
            ✅ Welcome back, {user.first_name || user.email}!
          </div>

          <div className="grid grid-cols-3">
            <div className="card">
              <h3>👤 Profile</h3>
              <p><strong>Email:</strong> {user.email}</p>
              <p><strong>Role:</strong> {user.role}</p>
              <p><strong>Email Verified:</strong> {user.is_email_verified ? '✅' : '❌'}</p>
            </div>
            
            <div className="card">
              <h3>🏢 Organizations</h3>
              <p>Organizations: 0</p>
              <p>Teams: 0</p>
              <button className="btn mt-4">Create Organization</button>
            </div>
            
            <div className="card">
              <h3>📊 Quick Stats</h3>
              <p>Leads: 0</p>
              <p>Campaigns: 0</p>
              <button className="btn mt-4">View Analytics</button>
            </div>
          </div>

          <div className="card">
            <h2>🎯 Next Steps</h2>
            <ul style={{ marginLeft: '20px', marginTop: '16px' }}>
              <li>✅ Authentication system working</li>
              <li>✅ Backend API connected</li>
              <li>✅ Database operational</li>
              <li>🔄 Frontend React app (in progress)</li>
              <li>⏳ Lead management system (Phase 2)</li>
            </ul>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="container">
      <div className="card" style={{ maxWidth: '400px', margin: '50px auto' }}>
        <div className="text-center mb-4">
          <h1>🚀 Oyi Lead Generator</h1>
          <p>{currentView === 'login' ? 'Sign in to your account' : 'Create your account'}</p>
        </div>

        {error && (
          <div className="alert alert-error">
            {error}
          </div>
        )}

        <form onSubmit={currentView === 'login' ? handleLogin : handleRegister}>
          {currentView === 'register' && (
            <div className="grid grid-cols-2">
              <div className="form-group">
                <label className="form-label">First Name</label>
                <input
                  className="form-input"
                  type="text"
                  name="firstName"
                  value={formData.firstName}
                  onChange={handleInputChange}
                  placeholder="John"
                />
              </div>
              <div className="form-group">
                <label className="form-label">Last Name</label>
                <input
                  className="form-input"
                  type="text"
                  name="lastName"
                  value={formData.lastName}
                  onChange={handleInputChange}
                  placeholder="Doe"
                />
              </div>
            </div>
          )}

          <div className="form-group">
            <label className="form-label">Email</label>
            <input
              className="form-input"
              type="email"
              name="email"
              value={formData.email}
              onChange={handleInputChange}
              placeholder="john@example.com"
              required
            />
          </div>

          <div className="form-group">
            <label className="form-label">Password</label>
            <input
              className="form-input"
              type="password"
              name="password"
              value={formData.password}
              onChange={handleInputChange}
              placeholder="Enter your password"
              required
            />
          </div>

          <button className="btn" type="submit" disabled={loading} style={{ width: '100%' }}>
            {loading ? 'Please wait...' : (currentView === 'login' ? 'Sign In' : 'Create Account')}
          </button>
        </form>

        <div className="text-center mt-4">
          <p>
            {currentView === 'login' ? "Don't have an account? " : "Already have an account? "}
            <button
              type="button"
              style={{ background: 'none', border: 'none', color: '#007bff', cursor: 'pointer', textDecoration: 'underline' }}
              onClick={() => setCurrentView(currentView === 'login' ? 'register' : 'login')}
            >
              {currentView === 'login' ? 'Sign up' : 'Sign in'}
            </button>
          </p>
        </div>
      </div>
    </div>
  );
}

export default App;
