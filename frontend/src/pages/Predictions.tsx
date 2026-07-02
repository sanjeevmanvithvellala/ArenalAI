import React, { useEffect, useState } from 'react';
import { matchAPI } from '../services/api';
import { MomentumChart } from '../components/MomentumChart';
import { Sparkles, TrendingUp, AlertCircle, FileText, CheckCircle2 } from 'lucide-react';

export const Predictions: React.FC = () => {
  const [matches, setMatches] = useState<any[]>([]);
  const [selectedMatch, setSelectedMatch] = useState<any>(null);
  const [prediction, setPrediction] = useState<any>(null);
  const [isLoading, setIsLoading] = useState(false);

  const loadMatches = async () => {
    try {
      const data = await matchAPI.list();
      setMatches(data.filter((m: any) => m.status === 'upcoming' || m.status === 'live'));
      if (data.length > 0 && !selectedMatch) {
        setSelectedMatch(data[0]);
      }
    } catch (err) {
      console.error(err);
    }
  };

  const getPrediction = async (matchId: string) => {
    setIsLoading(true);
    try {
      const pred = await matchAPI.getPrediction(matchId);
      setPrediction(pred);
    } catch (err) {
      console.error(err);
      setPrediction(null);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    loadMatches();
  }, []);

  useEffect(() => {
    if (selectedMatch) {
      getPrediction(selectedMatch.id);
    }
  }, [selectedMatch]);

  return (
    <div className="max-w-7xl mx-auto px-4 py-8 space-y-8">
      <div>
        <h1 className="text-2xl font-black text-white">AI Prediction Engine</h1>
        <p className="text-xs text-gray-400 mt-1">Mathematical projections of winners, player achievements, and expected goals (xG).</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
        {/* Match list */}
        <div className="glass-panel p-5 space-y-4">
          <h3 className="text-xs uppercase font-bold tracking-widest text-gray-400">Fixtures</h3>
          <div className="space-y-3 max-h-[450px] overflow-y-auto pr-1">
            {matches.map(m => (
              <div
                key={m.id}
                onClick={() => setSelectedMatch(m)}
                className={`p-3.5 rounded-xl border cursor-pointer transition-all flex flex-col justify-between ${
                  selectedMatch?.id === m.id
                    ? 'bg-accentCyan/15 border-accentCyan/30'
                    : 'bg-white/5 border-transparent hover:bg-white/10'
                }`}
              >
                <div className="flex justify-between text-[9px] font-mono text-gray-400 mb-1.5 uppercase">
                  <span>{m.sport}</span>
                  <span className={m.status === 'live' ? 'text-accentRose animate-pulse font-bold' : ''}>
                    {m.status}
                  </span>
                </div>
                <div className="font-bold text-xs text-gray-200">
                  {m.home_team.name} <span className="text-gray-500 font-light text-[10px]">vs</span> {m.away_team.name}
                </div>
              </div>
            ))}
            {matches.length === 0 && (
              <div className="text-xs text-center text-gray-400 py-8">
                No active/upcoming fixtures scheduled in database.
              </div>
            )}
          </div>
        </div>

        {/* Prediction Report */}
        <div className="md:col-span-2 space-y-6">
          {isLoading ? (
            <div className="glass-panel p-12 text-center text-xs text-gray-400 animate-pulse">
              Running prediction engine models...
            </div>
          ) : selectedMatch && prediction ? (
            <div className="glass-panel p-6 space-y-6">
              {/* Header */}
              <div className="border-b border-white/5 pb-4">
                <div className="flex justify-between items-center text-xs text-gray-400 font-mono mb-2">
                  <span>FORECAST REPORT</span>
                  <span>CONFIDENCE: {Math.round(prediction.confidence_score * 100)}%</span>
                </div>
                <h2 className="text-lg font-black text-white">
                  {selectedMatch.home_team.name} vs {selectedMatch.away_team.name}
                </h2>
              </div>

              {/* Core Predictions */}
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-6">
                {/* Winner Card */}
                <div className="bg-accentCyan/5 border border-accentCyan/10 p-5 rounded-2xl relative overflow-hidden flex flex-col justify-between h-36">
                  <div>
                    <Sparkles className="w-5 h-5 text-accentCyan mb-2" />
                    <p className="text-[10px] text-accentCyan uppercase font-mono tracking-wider">PROJECTED WINNER</p>
                    <p className="text-lg font-black text-white mt-1">{prediction.winner_predicted}</p>
                  </div>
                  <div className="text-[9px] text-gray-400">Model calculations completed with high probability.</div>
                </div>

                {/* Score / Goals */}
                <div className="bg-accentGold/5 border border-accentGold/10 p-5 rounded-2xl relative overflow-hidden flex flex-col justify-between h-36">
                  <div>
                    <TrendingUp className="w-5 h-5 text-accentGold mb-2" />
                    <p className="text-[10px] text-accentGold uppercase font-mono tracking-wider">EXPECTED OUTCOMES</p>
                    {prediction.expected_goals_home !== null ? (
                      <p className="text-sm font-bold text-white mt-1">
                        Expected Goals (xG): {prediction.expected_goals_home} - {prediction.expected_goals_away}
                      </p>
                    ) : (
                      <p className="text-sm font-bold text-white mt-1">High boundary totals expected</p>
                    )}
                    <p className="text-xs text-gray-300 mt-1">POTM: {prediction.player_of_match}</p>
                  </div>
                  <div className="text-[9px] text-gray-400">Scorer: {prediction.highest_scorer}</div>
                </div>
              </div>

              {/* Chart */}
              {selectedMatch.momentum_data && selectedMatch.momentum_data.length > 0 && (
                <div>
                  <h4 className="text-xs uppercase font-bold tracking-widest text-gray-400 mb-3 flex items-center gap-1">
                    <TrendingUp className="w-4 h-4 text-accentCyan" /> In-Match Live Momentum Chart
                  </h4>
                  <MomentumChart data={selectedMatch.momentum_data} sport={selectedMatch.sport} />
                </div>
              )}

              {/* Explanatory insights */}
              <div className="bg-white/5 border border-white/5 p-5 rounded-xl space-y-2">
                <h4 className="text-xs font-bold text-white flex items-center gap-1.5">
                  <FileText className="w-4 h-4 text-accentCyan" /> Prediction Rationale
                </h4>
                <p className="text-xs text-gray-300 leading-relaxed font-sans">{prediction.explanation}</p>
              </div>
            </div>
          ) : (
            <div className="glass-panel p-12 text-center text-xs text-gray-400">
              No matching upcoming fixture selected to display predictions.
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
