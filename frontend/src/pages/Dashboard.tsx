import React, { useEffect, useState } from 'react';
import { matchAPI, newsAPI } from '../services/api';
import { LiveScoreCard } from '../components/LiveScoreCard';
import { ChatWindow } from '../components/ChatWindow';
import { Sparkles, Trophy, Newspaper, MessageSquare, TrendingUp, Shield } from 'lucide-react';

export const Dashboard: React.FC = () => {
  const [liveMatches, setLiveMatches] = useState<any[]>([]);
  const [upcomingMatches, setUpcomingMatches] = useState<any[]>([]);
  const [groupedNews, setGroupedNews] = useState<any[]>([]);
  const [error, setError] = useState('');

  useEffect(() => {
    const fetchData = async () => {
      try {
        const matchesData = await matchAPI.list();
        setLiveMatches(matchesData.filter((m: any) => m.status === 'live'));
        setUpcomingMatches(matchesData.filter((m: any) => m.status === 'upcoming'));

        const newsData = await newsAPI.listGrouped();
        setGroupedNews(newsData);
      } catch (err) {
        console.error('Failed to load dashboard statistics:', err);
        setError('Connection fallback activated. Make sure the backend service is running.');
      }
    };
    fetchData();
  }, []);

  return (
    <div className="space-y-8 max-w-7xl mx-auto px-4 py-8">
      {/* Title Header */}
      <div className="flex justify-between items-start">
        <div>
          <h1 className="text-3xl font-black tracking-tight text-white flex items-center gap-2">
            Arenal<span className="text-accentCyan font-light">AI</span>
          </h1>
          <p className="text-sm text-gray-400 mt-1">
            Enterprise-grade multi-agent sports analytics platform.
          </p>
        </div>
        {error && (
          <div className="text-xs text-accentGold bg-accentGold/10 border border-accentGold/20 px-3 py-1.5 rounded-xl">
            {error}
          </div>
        )}
      </div>

      {/* Live scoreboard */}
      <div>
        <h3 className="text-sm uppercase font-bold tracking-widest text-gray-400 mb-4 flex items-center gap-2">
          <Trophy className="w-4 h-4 text-accentCyan" /> Live Matches
        </h3>
        {liveMatches.length > 0 ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {liveMatches.map((match) => (
              <LiveScoreCard key={match.id} match={match} />
            ))}
          </div>
        ) : (
          <div className="glass-panel p-6 text-center text-xs text-gray-400">
            No live games currently running. Wait for Celery tasks or see upcoming fixtures.
          </div>
        )}
      </div>

      {/* Main split dashboard panels */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Left panels: Chat Copilot (width: lg:col-span-2) */}
        <div className="lg:col-span-2 space-y-6">
          <h3 className="text-sm uppercase font-bold tracking-widest text-gray-400 flex items-center gap-2">
            <MessageSquare className="w-4 h-4 text-accentCyan" /> Arenal AI Copilot
          </h3>
          <ChatWindow />
        </div>

        {/* Right panels: Upcoming Games + News Highlights */}
        <div className="space-y-8">
          {/* Upcoming Matches */}
          <div>
            <h3 className="text-sm uppercase font-bold tracking-widest text-gray-400 mb-4 flex items-center gap-2">
              <TrendingUp className="w-4 h-4 text-accentCyan" /> Upcoming Predictions
            </h3>
            <div className="space-y-4">
              {upcomingMatches.slice(0, 2).map((match) => (
                <div key={match.id} className="glass-panel p-4 flex flex-col justify-between hover:border-white/20 transition-all duration-200">
                  <div className="flex justify-between text-xs font-mono text-gray-400 mb-2">
                    <span>{match.sport.toUpperCase()}</span>
                    <span>{new Date(match.match_time).toLocaleDateString([], { month: 'short', day: 'numeric' })}</span>
                  </div>
                  <div className="flex justify-between items-center my-1">
                    <span className="font-bold text-sm text-gray-200">{match.home_team.name}</span>
                    <span className="text-xs text-gray-500 font-bold">vs</span>
                    <span className="font-bold text-sm text-gray-200">{match.away_team.name}</span>
                  </div>
                  {match.prediction && (
                    <div className="mt-3 pt-3 border-t border-white/5 bg-accentCyan/5 p-2 rounded-lg text-xs">
                      <p className="text-accentCyan font-bold">Prediction: {match.prediction.winner_predicted}</p>
                      <p className="text-gray-400 mt-1 line-clamp-2">{match.prediction.explanation}</p>
                    </div>
                  )}
                </div>
              ))}
              {upcomingMatches.length === 0 && (
                <div className="glass-panel p-4 text-center text-xs text-gray-400">
                  No scheduled games in the database.
                </div>
              )}
            </div>
          </div>

          {/* News Intelligence */}
          <div>
            <h3 className="text-sm uppercase font-bold tracking-widest text-gray-400 mb-4 flex items-center gap-2">
              <Newspaper className="w-4 h-4 text-accentCyan" /> News Intelligence
            </h3>
            <div className="space-y-4">
              {groupedNews.slice(0, 3).map((group) => {
                const primary = group.primary_news;
                return (
                  <div key={group.group_id} className="glass-panel p-4 space-y-2 hover:border-white/20 transition-all duration-200">
                    <div className="flex justify-between items-center text-[10px] text-gray-400">
                      <span>{primary.source}</span>
                      <span>{primary.category}</span>
                    </div>
                    <h4 className="font-bold text-xs text-gray-200 hover:text-accentCyan transition-colors">
                      {primary.title}
                    </h4>
                    <p className="text-[11px] text-gray-400 line-clamp-2">
                      {primary.summary}
                    </p>
                    {group.duplicates && group.duplicates.length > 0 && (
                      <div className="text-[9px] text-accentCyan bg-accentCyan/5 inline-block px-1.5 py-0.5 rounded">
                        +{group.duplicates.length} duplicate sources grouped
                      </div>
                    )}
                  </div>
                );
              })}
              {groupedNews.length === 0 && (
                <div className="glass-panel p-4 text-center text-xs text-gray-400">
                  No news stories archived.
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
