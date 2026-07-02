import React, { useEffect, useState } from 'react';
import { api, authAPI } from '../services/api';
import { Database, ShieldAlert, Users, History, Activity } from 'lucide-react';

export const Admin: React.FC = () => {
  const [users, setUsers] = useState<any[]>([]);
  const [searches, setSearches] = useState<any[]>([]);
  const [isAdmin, setIsAdmin] = useState(false);
  const [status, setStatus] = useState('');
  const [isLoading, setIsLoading] = useState(false);

  const checkAdmin = async () => {
    try {
      const me = await authAPI.getMe();
      if (me.role === 'admin') {
        setIsAdmin(true);
        loadLogs();
      } else {
        setStatus('Access Denied. Admin privileges required.');
      }
    } catch (err) {
      console.error(err);
      setStatus('Access Denied. Please sign in as admin@arenalai.com.');
    }
  };

  const loadLogs = async () => {
    setIsLoading(true);
    try {
      const usersRes = await api.get('/admin/users');
      setUsers(usersRes.data);
      
      const searchRes = await api.get('/admin/searches');
      setSearches(searchRes.data);
    } catch (err) {
      console.error(err);
    } finally {
      setIsLoading(false);
    }
  };

  const triggerReseed = async () => {
    if (!window.confirm('Are you sure you want to re-seed the databases? This will reset all scores and details.')) return;
    setStatus('Re-seeding databases...');
    try {
      const res = await api.post('/admin/reseed');
      setStatus(res.data.message || 'Database seeded successfully!');
      loadLogs();
    } catch (err) {
      setStatus('Reseed failed. Check server logs.');
    }
  };

  useEffect(() => {
    checkAdmin();
  }, []);

  if (!isAdmin) {
    return (
      <div className="max-w-md mx-auto px-4 py-16 text-center space-y-4">
        <ShieldAlert className="w-12 h-12 text-accentGold mx-auto animate-bounce" />
        <h2 className="text-xl font-bold text-white">Administrator Restricted Area</h2>
        <p className="text-xs text-gray-400">
          This portal requires administrative privileges. Sign in with administrative credentials:
        </p>
        <div className="bg-white/5 p-4 rounded-xl text-left font-mono text-[11px] text-gray-300 space-y-1">
          <div>Email: <span className="text-accentCyan">admin@arenalai.com</span></div>
          <div>Password: <span className="text-accentCyan">adminpassword123</span></div>
        </div>
        <p className="text-xs text-accentGold">{status}</p>
      </div>
    );
  }

  return (
    <div className="max-w-6xl mx-auto px-4 py-8 space-y-8">
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
        <div>
          <h1 className="text-2xl font-black text-white flex items-center gap-2">
            <Activity className="w-6 h-6 text-accentCyan" /> Admin Dashboard
          </h1>
          <p className="text-xs text-gray-400 mt-1">Manage database indexes, seed data, and examine live query telemetry logs.</p>
        </div>
        <button
          onClick={triggerReseed}
          className="btn-primary py-2 text-xs flex items-center gap-1.5"
        >
          <Database className="w-4 h-4" />
          Force Database Re-seed
        </button>
      </div>

      {status && (
        <div className="bg-white/5 border border-white/10 px-4 py-2.5 rounded-xl text-xs text-accentCyan text-center">
          {status}
        </div>
      )}

      {isLoading ? (
        <div className="text-center text-xs text-gray-400 animate-pulse">Loading telemetry...</div>
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          {/* User List */}
          <div className="glass-panel p-5 space-y-4">
            <h3 className="text-xs uppercase font-bold tracking-widest text-gray-400 flex items-center gap-1.5">
              <Users className="w-4 h-4 text-accentCyan" /> User Accounts ({users.length})
            </h3>
            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs text-gray-300">
                <thead>
                  <tr className="border-b border-white/5 text-[10px] text-gray-400 font-mono">
                    <th className="pb-2">EMAIL</th>
                    <th className="pb-2">ROLE</th>
                    <th className="pb-2">CREATED AT</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-white/5">
                  {users.map(u => (
                    <tr key={u.id} className="hover:bg-white/5">
                      <td className="py-2.5 font-bold">{u.email}</td>
                      <td className="py-2.5">
                        <span className={`px-2 py-0.5 rounded-full text-[9px] font-bold ${
                          u.role === 'admin' ? 'bg-accentGold/15 text-accentGold' : 'bg-white/5 text-gray-400'
                        }`}>
                          {u.role}
                        </span>
                      </td>
                      <td className="py-2.5 text-gray-400">{new Date(u.created_at).toLocaleDateString()}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          {/* Search telemetry logs */}
          <div className="glass-panel p-5 space-y-4">
            <h3 className="text-xs uppercase font-bold tracking-widest text-gray-400 flex items-center gap-1.5">
              <History className="w-4 h-4 text-accentCyan" /> Query Telemetry logs ({searches.length})
            </h3>
            <div className="overflow-y-auto max-h-[350px] pr-2 space-y-2.5">
              {searches.map(s => (
                <div key={s.id} className="bg-black/20 border border-white/5 p-3 rounded-xl space-y-1">
                  <div className="flex justify-between items-center text-[9px] text-gray-400 font-mono">
                    <span>USER ID: {s.user_id.slice(0,8)}...</span>
                    <span>{new Date(s.created_at).toLocaleString([], { hour: '2-digit', minute: '2-digit' })}</span>
                  </div>
                  <p className="text-xs font-bold text-gray-200 font-mono bg-black/40 p-2 rounded border border-white/5">
                    {s.query}
                  </p>
                </div>
              ))}
              {searches.length === 0 && (
                <div className="text-xs text-center text-gray-500 py-8">No search metrics collected yet.</div>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
