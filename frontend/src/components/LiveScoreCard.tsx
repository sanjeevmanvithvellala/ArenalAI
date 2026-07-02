import React, { useEffect, useState } from 'react';
import { liveScoresWS } from '../services/websocket';

interface Team {
  name: string;
  logo_url?: string;
  sport: string;
}

interface MatchDetails {
  id: string;
  sport: string;
  match_time: string;
  status: string;
  score: string;
  win_probability: number;
  home_team: Team;
  away_team: Team;
}

interface LiveScoreCardProps {
  match: MatchDetails;
  onClick?: () => void;
}

export const LiveScoreCard: React.FC<LiveScoreCardProps> = ({ match, onClick }) => {
  const [score, setScore] = useState(match.score);
  const [status, setStatus] = useState(match.status);
  const [winProb, setWinProb] = useState(match.win_probability);

  useEffect(() => {
    // Subscribe to real-time updates via WebSockets
    const unsubscribe = liveScoresWS.subscribe((update) => {
      if (update.type === 'live_score_update' && update.match_id === match.id) {
        setScore(update.score);
        setWinProb(update.win_probability);
        if (update.status) setStatus(update.status);
      }
    });

    return () => {
      unsubscribe();
    };
  }, [match.id]);

  const homeProb = Math.round(winProb * 100);
  const awayProb = 100 - homeProb;

  return (
    <div 
      onClick={onClick}
      className="glass-panel glass-panel-hover p-5 cursor-pointer relative overflow-hidden flex flex-col justify-between h-48"
    >
      {/* Top Bar Status */}
      <div className="flex justify-between items-center mb-2">
        <span className="text-xs uppercase font-semibold text-gray-400 tracking-wider">
          {match.sport}
        </span>
        <span className={`text-[10px] uppercase font-bold tracking-wider px-2 py-0.5 rounded-full ${
          status === 'live' 
            ? 'bg-accentRose/15 text-accentRose border border-accentRose/20 animate-pulse'
            : status === 'completed'
            ? 'bg-accentGreen/15 text-accentGreen'
            : 'bg-white/5 text-gray-400'
        }`}>
          {status}
        </span>
      </div>

      {/* Match core layout */}
      <div className="flex justify-between items-center my-2 text-center">
        {/* Home Team */}
        <div className="flex-1">
          <p className="font-bold text-sm text-gray-100">{match.home_team.name}</p>
          <span className="text-xs text-gray-400">Home</span>
        </div>

        {/* Score display */}
        <div className="px-4 flex flex-col justify-center">
          <p className="text-xl font-black text-white tracking-tight">{score}</p>
          <span className="text-[10px] text-gray-400 font-mono mt-1">
            {new Date(match.match_time).toLocaleDateString([], { month: 'short', day: 'numeric' })}
          </span>
        </div>

        {/* Away Team */}
        <div className="flex-1">
          <p className="font-bold text-sm text-gray-100">{match.away_team.name}</p>
          <span className="text-xs text-gray-400">Away</span>
        </div>
      </div>

      {/* Win Probability Bar */}
      {status !== 'completed' && (
        <div className="mt-3">
          <div className="flex justify-between text-[10px] font-mono text-gray-400 mb-1">
            <span>Win Prob: {homeProb}%</span>
            <span>{awayProb}%</span>
          </div>
          <div className="w-full h-1.5 bg-white/5 rounded-full overflow-hidden flex">
            <div 
              style={{ width: `${homeProb}%` }} 
              className="bg-accentCyan transition-all duration-500" 
            />
            <div 
              style={{ width: `${awayProb}%` }} 
              className="bg-accentGold transition-all duration-500" 
            />
          </div>
        </div>
      )}
    </div>
  );
};
