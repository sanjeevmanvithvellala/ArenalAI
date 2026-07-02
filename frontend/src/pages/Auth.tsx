import React, { useState } from 'react';
import { authAPI } from '../services/api';
import { LogIn, UserPlus, Eye, ShieldAlert } from 'lucide-react';

interface AuthProps {
  onAuthSuccess: () => void;
}

export const Auth: React.FC<AuthProps> = ({ onAuthSuccess }) => {
  const [isLogin, setIsLogin] = useState(true);
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [role, setRole] = useState('user');
  
  const [status, setStatus] = useState('');
  const [error, setError] = useState('');
  const [isLoading, setIsLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!email.trim() || !password.trim()) return;
    
    setIsLoading(true);
    setError('');
    setStatus('');

    try {
      if (isLogin) {
        // Prepare credentials in form-urlencoded format
        const params = new URLSearchParams();
        params.append('username', email);
        params.append('password', password);
        
        const data = await authAPI.login(params);
        localStorage.setItem('access_token', data.access_token);
        localStorage.setItem('refresh_token', data.refresh_token);
        
        setStatus('Logged in successfully! Loading dashboard...');
        setTimeout(() => {
          onAuthSuccess();
        }, 1000);
      } else {
        await authAPI.register({ email, password, role });
        setStatus('Registered successfully! Swapping to login...');
        setTimeout(() => {
          setIsLogin(true);
          setPassword('');
        }, 1200);
      }
    } catch (err: any) {
      console.error(err);
      setError(
        err.response?.data?.detail || 
        'Connection error. Make sure the backend is running at http://localhost:8000'
      );
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="max-w-md mx-auto px-4 py-16 space-y-6">
      <div className="text-center">
        <h2 className="text-2xl font-black tracking-tight text-white uppercase">
          {isLogin ? 'Sign In to ArenalAI' : 'Create Account'}
        </h2>
        <p className="text-xs text-gray-400 mt-1">
          {isLogin ? 'Sign in to access favorites and advanced chat telemetry' : 'Join our enterprise-grade sports analytics network'}
        </p>
      </div>

      <div className="glass-panel p-6 space-y-4">
        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="space-y-1.5">
            <label className="text-[10px] text-gray-400 font-mono uppercase">Email Address</label>
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="name@company.com"
              className="glass-input w-full py-2 text-xs"
              required
            />
          </div>

          <div className="space-y-1.5">
            <label className="text-[10px] text-gray-400 font-mono uppercase">Password</label>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="••••••••"
              className="glass-input w-full py-2 text-xs"
              required
            />
          </div>

          {!isLogin && (
            <div className="space-y-1.5">
              <label className="text-[10px] text-gray-400 font-mono uppercase">Account Role</label>
              <select
                value={role}
                onChange={(e) => setRole(e.target.value)}
                className="glass-input w-full py-2 text-xs bg-darkBg"
              >
                <option value="user">Standard User</option>
                <option value="admin">Administrator</option>
              </select>
            </div>
          )}

          {error && (
            <div className="bg-accentRose/10 border border-accentRose/20 p-3 rounded-lg text-xs text-accentRose text-center font-sans">
              {error}
            </div>
          )}

          {status && (
            <div className="bg-accentGreen/10 border border-accentGreen/20 p-3 rounded-lg text-xs text-accentGreen text-center font-sans">
              {status}
            </div>
          )}

          <button
            type="submit"
            disabled={isLoading}
            className="btn-primary w-full text-xs font-bold py-2.5 flex items-center justify-center gap-1.5 mt-2"
          >
            {isLogin ? <LogIn className="w-4 h-4" /> : <UserPlus className="w-4 h-4" />}
            {isLogin ? 'Authenticate Access' : 'Create Credentials'}
          </button>
        </form>

        <div className="text-center pt-2">
          <button
            onClick={() => {
              setIsLogin(!isLogin);
              setError('');
              setStatus('');
            }}
            className="text-[11px] text-gray-400 hover:text-accentCyan transition-colors"
          >
            {isLogin ? "Don't have credentials? Create account" : 'Already registered? Authenticate here'}
          </button>
        </div>
      </div>

      {isLogin && (
        <div className="bg-white/5 border border-white/5 rounded-xl p-4 space-y-2">
          <p className="text-[10px] text-gray-400 uppercase font-mono tracking-wider flex items-center gap-1">
            <ShieldAlert className="w-3.5 h-3.5 text-accentGold" /> Test Credentials (Auto-Seeded)
          </p>
          <div className="text-[10px] font-mono text-gray-300 space-y-1">
            <div>Admin: <span className="text-accentCyan">admin@arenalai.com</span> / <span className="text-accentCyan">adminpassword123</span></div>
            <div>User: <span className="text-accentCyan">user@arenalai.com</span> / <span className="text-accentCyan">userpassword123</span></div>
          </div>
        </div>
      )}
    </div>
  );
};
