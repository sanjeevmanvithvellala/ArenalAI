import React, { useEffect, useState } from 'react';
import { playerAPI, authAPI } from '../services/api';
import { RadarChart } from '../components/RadarChart';
import { User, Star, Search, ShieldCheck } from 'lucide-react';

export const Players: React.FC = () => {
  const [players, setPlayers] = useState<any[]>([]);
  const [search, setSearch] = useState('');
  const [selectedPlayer, setSelectedPlayer] = useState<any>(null);
  const [favorites, setFavorites] = useState<string[]>([]);
  
  // Comparison state
  const [compareMode, setCompareMode] = useState(false);
  const [compareTargetId, setCompareTargetId] = useState('');
  const [comparisonResult, setComparisonResult] = useState<any>(null);

  const loadPlayers = async () => {
    try {
      const data = await playerAPI.list({ search });
      setPlayers(data);
      if (data.length > 0 && !selectedPlayer) {
        setSelectedPlayer(data[0]);
      }
    } catch (err) {
      console.error(err);
    }
  };

  const loadFavorites = async () => {
    const token = localStorage.getItem('access_token');
    if (!token) return;
    try {
      const favs = await authAPI.getFavorites();
      setFavorites(favs.map((f: any) => f.id));
    } catch (err) {
      console.error(err);
    }
  };

  useEffect(() => {
    loadPlayers();
  }, [search]);

  useEffect(() => {
    loadFavorites();
  }, []);

  const toggleFavorite = async (playerId: string) => {
    const token = localStorage.getItem('access_token');
    if (!token) {
      alert('Please sign in to save favorite players!');
      return;
    }
    
    try {
      if (favorites.includes(playerId)) {
        await authAPI.removeFavorite(playerId);
        setFavorites(favorites.filter(id => id !== playerId));
      } else {
        await authAPI.addFavorite(playerId);
        setFavorites([...favorites, playerId]);
      }
    } catch (err) {
      console.error(err);
    }
  };

  const startComparison = async (targetId: string) => {
    if (!selectedPlayer) return;
    try {
      const result = await playerAPI.compare({
        player1_id: selectedPlayer.id,
        player2_id: targetId
      });
      setComparisonResult(result);
      setCompareMode(true);
    } catch (err) {
      alert('Cannot compare players of different sports!');
    }
  };

  // Convert career stats object to recharts-compatible array
  const getChartData = () => {
    if (!comparisonResult) return [];
    const p1Stats = comparisonResult.player1.career_stats;
    const p2Stats = comparisonResult.player2.career_stats;
    const commonKeys = Object.keys(p1Stats).filter(k => typeof p1Stats[k] === 'number');
    
    return commonKeys.map(key => {
      const val1 = p1Stats[key];
      const val2 = p2Stats[key];
      // Normalize values to fit on 0-100 scale for visual overlay
      const maxVal = Math.max(val1, val2, 1);
      return {
        metric: key.replace('_', ' ').replace('ipl ', '').toUpperCase(),
        p1: Math.round((val1 / maxVal) * 100),
        p2: Math.round((val2 / maxVal) * 100)
      };
    });
  };

  return (
    <div className="max-w-7xl mx-auto px-4 py-8 space-y-8">
      <div>
        <h1 className="text-2xl font-black text-white">Player Analytics</h1>
        <p className="text-xs text-gray-400 mt-1">Detailed player profiles, forms, radar charts, and comparative analytics.</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
        {/* Left Side: Search & Player List */}
        <div className="glass-panel p-5 space-y-4">
          <div className="relative">
            <Search className="w-4 h-4 text-gray-400 absolute left-3 top-3.5" />
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search players..."
              className="glass-input w-full pl-9 py-2 text-xs"
            />
          </div>

          <div className="space-y-2 h-[450px] overflow-y-auto pr-2">
            {players.map(p => (
              <div
                key={p.id}
                onClick={() => {
                  setSelectedPlayer(p);
                  setCompareMode(false);
                  setComparisonResult(null);
                }}
                className={`p-3 rounded-xl cursor-pointer flex justify-between items-center transition-all ${
                  selectedPlayer?.id === p.id && !compareMode
                    ? 'bg-accentCyan/15 border border-accentCyan/30'
                    : 'bg-white/5 border border-transparent hover:bg-white/10'
                }`}
              >
                <div>
                  <h4 className="font-bold text-xs text-gray-200">{p.name}</h4>
                  <span className="text-[10px] text-gray-400">{p.sport.toUpperCase()} &bull; {p.position}</span>
                </div>
                <button 
                  onClick={(e) => {
                    e.stopPropagation();
                    toggleFavorite(p.id);
                  }}
                  className="text-gray-400 hover:text-accentGold transition-colors"
                >
                  <Star className={`w-4 h-4 ${favorites.includes(p.id) ? 'fill-accentGold text-accentGold' : ''}`} />
                </button>
              </div>
            ))}
          </div>
        </div>

        {/* Right Side: Player Profile Details / Comparison view */}
        <div className="md:col-span-2 space-y-6">
          {!compareMode && selectedPlayer ? (
            <div className="glass-panel p-6 space-y-6">
              {/* Profile Top Bar */}
              <div className="flex justify-between items-start border-b border-white/5 pb-4">
                <div>
                  <h2 className="text-xl font-bold text-white">{selectedPlayer.name}</h2>
                  <p className="text-xs text-gray-400">{selectedPlayer.position} &bull; {selectedPlayer.country}</p>
                </div>
                <div className="flex gap-2">
                  <button 
                    onClick={() => toggleFavorite(selectedPlayer.id)}
                    className="btn-secondary px-3 py-1.5 text-xs flex items-center gap-1"
                  >
                    <Star className={`w-3.5 h-3.5 ${favorites.includes(selectedPlayer.id) ? 'fill-accentGold text-accentGold' : ''}`} />
                    Favorite
                  </button>
                  <select 
                    onChange={(e) => {
                      if (e.target.value) startComparison(e.target.value);
                    }}
                    defaultValue=""
                    className="glass-input py-1.5 px-3 text-xs bg-darkBg"
                  >
                    <option value="" disabled>Compare with...</option>
                    {players
                      .filter(p => p.id !== selectedPlayer.id && p.sport === selectedPlayer.sport)
                      .map(p => (
                        <option key={p.id} value={p.id}>{p.name}</option>
                      ))
                    }
                  </select>
                </div>
              </div>

              {/* Statistics Grid */}
              <div>
                <h3 className="text-xs uppercase font-bold tracking-widest text-gray-400 mb-3">Career Statistics</h3>
                <div className="grid grid-cols-2 sm:grid-cols-3 gap-4">
                  {Object.entries(selectedPlayer.career_stats).map(([key, val]) => (
                    <div key={key} className="bg-black/20 border border-white/5 p-3 rounded-xl text-center">
                      <p className="text-[10px] text-gray-400 uppercase font-mono">{key.replace('_', ' ')}</p>
                      <p className="text-base font-black text-white mt-1">{String(val)}</p>
                    </div>
                  ))}
                </div>
              </div>

              {/* Strengths / Weaknesses */}
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-6">
                <div>
                  <h3 className="text-xs uppercase font-bold tracking-widest text-accentGreen mb-2.5">Strengths</h3>
                  <ul className="space-y-1 text-xs text-gray-300">
                    {selectedPlayer.strengths.map((str: string, i: number) => (
                      <li key={i} className="flex items-center gap-1.5">
                        <span className="w-1.5 h-1.5 bg-accentGreen rounded-full" />
                        {str}
                      </li>
                    ))}
                  </ul>
                </div>
                <div>
                  <h3 className="text-xs uppercase font-bold tracking-widest text-accentRose mb-2.5">Weaknesses</h3>
                  <ul className="space-y-1 text-xs text-gray-300">
                    {selectedPlayer.weaknesses.map((weak: string, i: number) => (
                      <li key={i} className="flex items-center gap-1.5">
                        <span className="w-1.5 h-1.5 bg-accentRose rounded-full" />
                        {weak}
                      </li>
                    ))}
                  </ul>
                </div>
              </div>

              {/* AI Summary */}
              {selectedPlayer.ai_summary && (
                <div className="bg-accentCyan/5 border border-accentCyan/10 p-4 rounded-xl space-y-1">
                  <h4 className="text-xs font-bold text-accentCyan flex items-center gap-1">
                    <ShieldCheck className="w-4 h-4" /> AI Summary & Scout Report
                  </h4>
                  <p className="text-xs text-gray-300 leading-relaxed">{selectedPlayer.ai_summary}</p>
                </div>
              )}
            </div>
          ) : compareMode && comparisonResult ? (
            <div className="glass-panel p-6 space-y-6">
              {/* Comparison Header */}
              <div className="flex justify-between items-center border-b border-white/5 pb-4">
                <div className="flex-1 text-center">
                  <h3 className="text-lg font-bold text-accentCyan">{comparisonResult.player1.name}</h3>
                  <span className="text-[10px] text-gray-400">{comparisonResult.player1.position}</span>
                </div>
                <span className="text-xs font-bold text-gray-500 uppercase px-4">VS</span>
                <div className="flex-1 text-center">
                  <h3 className="text-lg font-bold text-accentGold">{comparisonResult.player2.name}</h3>
                  <span className="text-[10px] text-gray-400">{comparisonResult.player2.position}</span>
                </div>
              </div>

              {/* Radar Chart Overlay */}
              <div>
                <h4 className="text-xs uppercase font-bold tracking-widest text-gray-400 mb-3 text-center">Radar overlay comparison</h4>
                <RadarChart 
                  player1Name={comparisonResult.player1.name} 
                  player2Name={comparisonResult.player2.name} 
                  data={getChartData()} 
                />
              </div>

              {/* Comparison AI analysis */}
              <div className="bg-white/5 border border-white/5 p-4 rounded-xl">
                <h4 className="text-xs font-bold text-white mb-1.5 flex items-center gap-1.5">
                  <Star className="w-4 h-4 text-accentGold" /> H2H AI Scouting Insights
                </h4>
                <p className="text-xs text-gray-300 leading-relaxed">{comparisonResult.ai_comparison}</p>
              </div>

              <button 
                onClick={() => {
                  setCompareMode(false);
                  setComparisonResult(null);
                }}
                className="btn-secondary w-full text-xs font-bold py-2"
              >
                Close Comparison Details
              </button>
            </div>
          ) : (
            <div className="glass-panel p-6 text-center text-xs text-gray-400">
              Select a player to view profiles or begin statistical analytics overlays.
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
