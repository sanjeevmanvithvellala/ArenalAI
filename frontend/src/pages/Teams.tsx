import React, { useEffect, useState } from 'react';
import { teamAPI } from '../services/api';
import { ShieldAlert, Star, Trophy } from 'lucide-react';

export const Teams: React.FC = () => {
  const [teams, setTeams] = useState<any[]>([]);
  const [selectedTeam, setSelectedTeam] = useState<any>(null);

  const loadTeams = async () => {
    try {
      const data = await teamAPI.list();
      setTeams(data);
      if (data.length > 0) {
        setSelectedTeam(data[0]);
      }
    } catch (err) {
      console.error(err);
    }
  };

  useEffect(() => {
    loadTeams();
  }, []);

  return (
    <div className="max-w-7xl mx-auto px-4 py-8 space-y-8">
      <div>
        <h1 className="text-2xl font-black text-white">Team Analytics</h1>
        <p className="text-xs text-gray-400 mt-1">Aggregated team standings, home/away ratios, passing indices, and tactical insights.</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
        {/* Left List */}
        <div className="glass-panel p-5 space-y-3">
          <h3 className="text-xs uppercase font-bold tracking-widest text-gray-400 mb-2">Sports Rosters</h3>
          <div className="space-y-2 max-h-[450px] overflow-y-auto pr-1">
            {teams.map(t => (
              <div
                key={t.id}
                onClick={() => setSelectedTeam(t)}
                className={`p-3 rounded-xl cursor-pointer transition-all border ${
                  selectedTeam?.id === t.id
                    ? 'bg-accentCyan/15 border-accentCyan/30'
                    : 'bg-white/5 border-transparent hover:bg-white/10'
                }`}
              >
                <h4 className="font-bold text-xs text-gray-200">{t.name}</h4>
                <span className="text-[10px] text-gray-400 uppercase tracking-wider">{t.sport} &bull; {t.country}</span>
              </div>
            ))}
          </div>
        </div>

        {/* Right Details Panel */}
        <div className="md:col-span-2">
          {selectedTeam ? (
            <div className="glass-panel p-6 space-y-6">
              <div className="border-b border-white/5 pb-4">
                <h2 className="text-xl font-bold text-white">{selectedTeam.name}</h2>
                <p className="text-xs text-gray-400">Sport: {selectedTeam.sport.toUpperCase()} | Country: {selectedTeam.country}</p>
              </div>

              {/* Statistics Grid */}
              <div>
                <h3 className="text-xs uppercase font-bold tracking-widest text-gray-400 mb-3.5 flex items-center gap-1.5">
                  <Trophy className="w-4 h-4 text-accentCyan" /> Performance Metrics
                </h3>
                <div className="grid grid-cols-2 sm:grid-cols-3 gap-4">
                  {Object.entries(selectedTeam.statistics).map(([key, val]) => (
                    <div key={key} className="bg-black/20 border border-white/5 p-4 rounded-xl text-center">
                      <p className="text-[9px] text-gray-400 font-mono uppercase tracking-wider">{key.replace('_', ' ')}</p>
                      <p className="text-lg font-black text-white mt-1">{String(val)}{key.includes('win') || key.includes('accuracy') || key.includes('possession') ? '%' : ''}</p>
                    </div>
                  ))}
                </div>
              </div>

              {/* AI Insights Card */}
              {selectedTeam.ai_insights && (
                <div className="bg-accentGold/5 border border-accentGold/10 p-5 rounded-xl space-y-2">
                  <h4 className="text-xs font-bold text-accentGold flex items-center gap-1.5">
                    <Star className="w-4 h-4" /> AI Playstyle & Tactical Report
                  </h4>
                  <p className="text-xs text-gray-300 leading-relaxed font-sans">{selectedTeam.ai_insights}</p>
                </div>
              )}
            </div>
          ) : (
            <div className="glass-panel p-6 text-center text-xs text-gray-400">
              Select a team to display tactical analytics report.
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
