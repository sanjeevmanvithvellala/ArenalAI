import { useState, useEffect } from 'react';
import { Dashboard } from './pages/Dashboard';
import { Players } from './pages/Players';
import { Teams } from './pages/Teams';
import { Predictions } from './pages/Predictions';
import { News } from './pages/News';
import { Admin } from './pages/Admin';
import { Auth } from './pages/Auth';
import { authAPI } from './services/api';
import { Sparkles, Trophy, Shield, LogOut, LogIn, Award } from 'lucide-react';

function App() {
  const [activeTab, setActiveTab] = useState('dashboard');
  const [user, setUser] = useState<any>(null);

  const fetchUser = async () => {
    const token = localStorage.getItem('access_token');
    if (!token) {
      setUser(null);
      return;
    }
    try {
      const me = await authAPI.getMe();
      setUser(me);
    } catch (err) {
      console.error('Session validation failed:', err);
      handleLogout();
    }
  };

  const handleLogout = () => {
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
    setUser(null);
    if (activeTab === 'admin') {
      setActiveTab('dashboard');
    }
  };

  useEffect(() => {
    fetchUser();
  }, [activeTab]);

  return (
    <div className="min-h-screen flex flex-col bg-darkBg text-gray-100 pb-12">
      {/* Navbar Header */}
      <header className="sticky top-0 z-50 backdrop-blur-md bg-[#090d16]/75 border-b border-white/5">
        <div className="max-w-7xl mx-auto px-6 py-4 flex flex-col sm:flex-row justify-between items-center gap-4">
          {/* Logo */}
          <div 
            onClick={() => setActiveTab('dashboard')}
            className="flex items-center gap-2 cursor-pointer group"
          >
            <Trophy className="w-6 h-6 text-accentCyan group-hover:scale-110 transition-transform duration-200" />
            <span className="text-lg font-black tracking-wider text-white">
              ARENAL<span className="text-accentCyan font-light">AI</span>
            </span>
          </div>

          {/* Navigation Links */}
          <nav className="flex items-center gap-1.5 bg-black/40 p-1 rounded-xl border border-white/5 text-xs">
            {[
              { id: 'dashboard', label: 'Dashboard' },
              { id: 'players', label: 'Players' },
              { id: 'teams', label: 'Teams' },
              { id: 'predictions', label: 'Predictions' },
              { id: 'news', label: 'News' },
              ...(user && user.role === 'admin' ? [{ id: 'admin', label: 'Admin' }] : [])
            ].map((tab) => (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={`px-3 py-1.5 rounded-lg font-bold transition-all ${
                  activeTab === tab.id
                    ? 'bg-white/10 text-white shadow-sm'
                    : 'text-gray-400 hover:text-white'
                }`}
              >
                {tab.label}
              </button>
            ))}
          </nav>

          {/* Auth Trigger */}
          <div className="flex items-center gap-3">
            {user ? (
              <div className="flex items-center gap-3">
                <span className="text-[11px] text-gray-400 max-w-[120px] truncate font-mono">
                  {user.email}
                </span>
                <button
                  onClick={handleLogout}
                  className="bg-white/5 hover:bg-accentRose/10 border border-white/5 hover:border-accentRose/20 text-gray-400 hover:text-accentRose px-3 py-1.5 rounded-lg text-xs font-bold flex items-center gap-1.5 transition-all"
                >
                  <LogOut className="w-3.5 h-3.5" />
                  Sign Out
                </button>
              </div>
            ) : (
              <button
                onClick={() => setActiveTab('auth')}
                className="btn-primary py-1.5 px-4 text-xs flex items-center gap-1.5"
              >
                <LogIn className="w-3.5 h-3.5" />
                Authenticate
              </button>
            )}
          </div>
        </div>
      </header>

      {/* Main Panel Content */}
      <main className="flex-1 mt-6">
        {activeTab === 'dashboard' && <Dashboard />}
        {activeTab === 'players' && <Players />}
        {activeTab === 'teams' && <Teams />}
        {activeTab === 'predictions' && <Predictions />}
        {activeTab === 'news' && <News />}
        {activeTab === 'admin' && <Admin />}
        {activeTab === 'auth' && <Auth onAuthSuccess={() => setActiveTab('dashboard')} />}
      </main>

      {/* Footer */}
      <footer className="max-w-7xl mx-auto px-6 pt-12 text-center text-[10px] text-gray-500 border-t border-white/5 w-full mt-12 space-y-1">
        <div>&copy; {new Date().getFullYear()} ArenalAI. Real-time sports agent engine logs telemetry.</div>
        <div className="flex justify-center gap-2 font-mono">
          <span>STATION: WEB_HOST_CLIENT</span>
          <span>&bull;</span>
          <span>STATUS: SYNCED</span>
        </div>
      </footer>
    </div>
  );
}

export default App;
