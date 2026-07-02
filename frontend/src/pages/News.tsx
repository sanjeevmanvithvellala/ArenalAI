import React, { useEffect, useState } from 'react';
import { newsAPI } from '../services/api';
import { Newspaper, AlertCircle, Bookmark, Link, ExternalLink } from 'lucide-react';

export const News: React.FC = () => {
  const [groupedNews, setGroupedNews] = useState<any[]>([]);
  const [category, setCategory] = useState<string>('');
  const [isLoading, setIsLoading] = useState(false);

  const loadNews = async () => {
    setIsLoading(true);
    try {
      const data = await newsAPI.listGrouped(category || undefined);
      setGroupedNews(data);
    } catch (err) {
      console.error(err);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    loadNews();
  }, [category]);

  return (
    <div className="max-w-4xl mx-auto px-4 py-8 space-y-8">
      {/* Header */}
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
        <div>
          <h1 className="text-2xl font-black text-white flex items-center gap-2">
            <Newspaper className="w-6 h-6 text-accentCyan" /> News Intelligence
          </h1>
          <p className="text-xs text-gray-400 mt-1">Real-time news clustering, duplicate groupings, and high-impact summaries.</p>
        </div>
        <div className="flex gap-2">
          {['', 'Cricket', 'Football'].map((cat) => (
            <button
              key={cat}
              onClick={() => setCategory(cat)}
              className={`px-3 py-1.5 rounded-lg text-xs font-bold transition-all border ${
                category === cat
                  ? 'bg-accentCyan/20 border-accentCyan text-white shadow-md shadow-cyan-500/10'
                  : 'bg-white/5 border-transparent text-gray-400 hover:bg-white/10'
              }`}
            >
              {cat || 'All Sports'}
            </button>
          ))}
        </div>
      </div>

      {/* Grouped news stories */}
      {isLoading ? (
        <div className="text-center text-xs text-gray-400 py-12 animate-pulse">
          Fetching news index and clustering articles...
        </div>
      ) : (
        <div className="space-y-6">
          {groupedNews.map((group) => {
            const primary = group.primary_news;
            return (
              <div 
                key={group.group_id} 
                className="glass-panel p-6 space-y-4 hover:border-white/15 transition-all duration-200"
              >
                {/* Meta details */}
                <div className="flex justify-between items-center text-[10px] text-gray-400 font-mono">
                  <div className="flex items-center gap-2">
                    <span className="bg-white/5 px-2 py-0.5 rounded text-gray-300 font-semibold">{primary.source}</span>
                    <span>&bull;</span>
                    <span>{new Date(primary.published_at).toLocaleString([], { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' })}</span>
                  </div>
                  {primary.is_important && (
                    <span className="text-accentRose font-bold bg-accentRose/10 px-2 py-0.5 rounded border border-accentRose/20">
                      🚨 HIGH IMPACT
                    </span>
                  )}
                </div>

                {/* Title & summary */}
                <div className="space-y-2">
                  <h3 className="text-base font-extrabold text-white leading-snug">
                    {primary.title}
                  </h3>
                  <p className="text-xs text-gray-300 leading-relaxed font-sans">
                    {primary.summary}
                  </p>
                </div>

                {/* Duplicated coverage groups */}
                {group.duplicates && group.duplicates.length > 0 && (
                  <div className="pt-4 border-t border-white/5 space-y-2">
                    <p className="text-[10px] text-gray-400 uppercase tracking-widest font-bold">
                      Coverage Group Overlap ({group.duplicates.length + 1} sources)
                    </p>
                    <div className="flex flex-wrap gap-2">
                      <div className="bg-white/5 border border-white/10 rounded px-2.5 py-1 text-[10px] text-gray-300 flex items-center gap-1">
                        <Bookmark className="w-3 h-3 text-accentCyan" />
                        {primary.source} (Primary)
                      </div>
                      {group.duplicates.map((dup: any) => (
                        <a
                          key={dup.id}
                          href={dup.url || '#'}
                          target="_blank"
                          rel="noreferrer"
                          className="bg-white/5 border border-white/5 hover:border-white/15 rounded px-2.5 py-1 text-[10px] text-gray-400 hover:text-white flex items-center gap-1 transition-all"
                        >
                          <Link className="w-3 h-3 text-gray-500" />
                          {dup.source}
                          <ExternalLink className="w-2.5 h-2.5" />
                        </a>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            );
          })}
          {groupedNews.length === 0 && (
            <div className="glass-panel p-8 text-center text-xs text-gray-400">
              No news articles found under this category.
            </div>
          )}
        </div>
      )}
    </div>
  );
};
