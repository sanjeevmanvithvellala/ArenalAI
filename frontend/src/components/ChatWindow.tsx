import React, { useState } from 'react';
import { Send, Sparkles, ChevronDown, ChevronUp, BarChart3, Database } from 'lucide-react';
import { chatAPI } from '../services/api';
import { RadarChart } from './RadarChart';
import { MomentumChart } from './MomentumChart';

interface Message {
  role: 'user' | 'assistant';
  content: string;
  agent_steps?: Array<{
    agent: string;
    action: string;
    details: string;
  }>;
  recommended_charts?: string[];
}

export const ChatWindow: React.FC = () => {
  const [query, setQuery] = useState('');
  const [messages, setMessages] = useState<Message[]>([
    {
      role: 'assistant',
      content: "Hello! I am the ArenalAI sports supervisor copilot. Ask me questions like:\n* 'Who scored the most runs in IPL?'\n* 'Compare Virat Kohli and Bukayo Saka'\n* 'Predict tomorrow's match between Man City and Arsenal'\n* 'Tell me the offside rule in football'"
    }
  ]);
  const [isLoading, setIsLoading] = useState(false);
  const [showSteps, setShowSteps] = useState<Record<number, boolean>>({});

  const handleSend = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!query.trim() || isLoading) return;

    const userQuery = query;
    setQuery('');
    
    // Add user message
    const updatedMessages = [...messages, { role: 'user' as const, content: userQuery }];
    setMessages(updatedMessages);
    setIsLoading(true);

    try {
      // Map history to backend format
      const historyPayload = messages.map(m => ({ role: m.role, content: m.content }));
      
      const response = await chatAPI.sendQuery(userQuery, historyPayload);
      
      setMessages([
        ...updatedMessages,
        {
          role: 'assistant',
          content: response.answer,
          agent_steps: response.agent_steps,
          recommended_charts: response.recommended_charts
        }
      ]);
    } catch (error) {
      console.error('Chat error:', error);
      setMessages([
        ...updatedMessages,
        {
          role: 'assistant',
          content: "Sorry, I ran into an error communicating with the agent coordinator service. Check if the backend is running at http://localhost:8000."
        }
      ]);
    } finally {
      setIsLoading(false);
    }
  };

  const toggleSteps = (index: number) => {
    setShowSteps(prev => ({ ...prev, [index]: !prev[index] }));
  };

  // Static mock dataset for visual overlays in chat
  const mockRadarData = [
    { metric: 'Consistency', p1: 95, p2: 70 },
    { metric: 'Power Strike', p1: 80, p2: 90 },
    { metric: 'Defense Rating', p1: 75, p2: 85 },
    { metric: 'Recent Form', p1: 90, p2: 78 },
    { metric: 'Conversion Rate', p1: 88, p2: 60 }
  ];

  const mockMomentumData = [
    { over: 2, value: 5 },
    { over: 4, value: -12 },
    { over: 6, value: 15 },
    { over: 8, value: 24 },
    { over: 10, value: 8 },
    { over: 12, value: -20 },
    { over: 14, value: -35 },
    { over: 16, value: 10 },
    { over: 18, value: 38 },
    { over: 20, value: 45 }
  ];

  return (
    <div className="glass-panel flex flex-col h-[600px] w-full overflow-hidden">
      {/* Header */}
      <div className="flex items-center justify-between px-6 py-4 bg-white/5 border-b border-white/5">
        <div className="flex items-center gap-2">
          <Sparkles className="w-5 h-5 text-accentCyan" />
          <h3 className="font-extrabold text-sm tracking-wide uppercase text-white">Multi-Agent Copilot Chat</h3>
        </div>
        <div className="flex items-center gap-1.5 text-xs text-accentCyan bg-accentCyan/10 px-2 py-0.8 rounded-full border border-accentCyan/20">
          <Database className="w-3.5 h-3.5" />
          <span>Active SQL + RAG</span>
        </div>
      </div>

      {/* Message Area */}
      <div className="flex-1 overflow-y-auto p-6 space-y-6">
        {messages.map((msg, idx) => (
          <div 
            key={idx} 
            className={`flex flex-col max-w-[85%] ${
              msg.role === 'user' ? 'ml-auto items-end' : 'items-start'
            }`}
          >
            {/* Collapsible Coordinator Agent Steps */}
            {msg.role === 'assistant' && msg.agent_steps && msg.agent_steps.length > 0 && (
              <div className="w-full mb-3 text-xs bg-white/5 rounded-xl border border-white/5 overflow-hidden">
                <button 
                  onClick={() => toggleSteps(idx)}
                  className="w-full flex justify-between items-center px-4 py-2 hover:bg-white/5 text-gray-400 font-semibold"
                >
                  <span className="flex items-center gap-1">
                    <Database className="w-3.5 h-3.5 text-accentCyan" />
                    Agent Orchestration Logs ({msg.agent_steps.length} steps)
                  </span>
                  {showSteps[idx] ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
                </button>
                {showSteps[idx] && (
                  <div className="px-4 py-3 space-y-2 border-t border-white/5 bg-black/10 font-mono text-[10px] text-gray-300">
                    {msg.agent_steps.map((step, sIdx) => (
                      <div key={sIdx} className="flex gap-2">
                        <span className="text-accentCyan">[{step.agent}]</span>
                        <span className="text-gray-400">&rarr;</span>
                        <span className="text-accentGold">{step.action}:</span>
                        <span>{step.details}</span>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            )}

            {/* Bubble */}
            <div className={`rounded-2xl p-4 text-sm leading-relaxed ${
              msg.role === 'user' 
                ? 'bg-gradient-to-r from-accentCyan to-blue-600 text-white rounded-br-none shadow-lg shadow-cyan-500/10'
                : 'bg-white/5 text-gray-200 border border-white/5 rounded-bl-none'
            }`}>
              <p className="whitespace-pre-line">{msg.content}</p>
            </div>

            {/* Inline Rendered Charts from recommendations */}
            {msg.role === 'assistant' && msg.recommended_charts && msg.recommended_charts.length > 0 && (
              <div className="w-full mt-4 space-y-4">
                {msg.recommended_charts.includes('radar') && (
                  <div>
                    <p className="text-xs text-gray-400 font-semibold mb-1.5 flex items-center gap-1.5">
                      <BarChart3 className="w-3.5 h-3.5 text-accentCyan" />
                      Visual Analytics Overlay: Stats comparison
                    </p>
                    <RadarChart player1Name="Virat Kohli" player2Name="Pat Cummins" data={mockRadarData} />
                  </div>
                )}
                {msg.recommended_charts.includes('momentum') && (
                  <div>
                    <p className="text-xs text-gray-400 font-semibold mb-1.5 flex items-center gap-1.5">
                      <BarChart3 className="w-3.5 h-3.5 text-accentCyan" />
                      Visual Analytics Overlay: Match Momentum Timeline
                    </p>
                    <MomentumChart data={mockMomentumData} sport="football" />
                  </div>
                )}
              </div>
            )}
          </div>
        ))}
        {isLoading && (
          <div className="flex items-center gap-2 text-xs text-gray-400 font-mono">
            <div className="w-1.5 h-1.5 bg-accentCyan rounded-full animate-bounce" />
            <div className="w-1.5 h-1.5 bg-accentCyan rounded-full animate-bounce [animation-delay:0.2s]" />
            <div className="w-1.5 h-1.5 bg-accentCyan rounded-full animate-bounce [animation-delay:0.4s]" />
            <span>Agent coordinator compiling query plan...</span>
          </div>
        )}
      </div>

      {/* Input bar */}
      <form onSubmit={handleSend} className="px-6 py-4 bg-white/5 border-t border-white/5 flex gap-3">
        <input
          type="text"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Ask about players, live predictions, or tournament rules..."
          className="flex-1 glass-input py-2.5 text-sm"
        />
        <button 
          type="submit" 
          disabled={isLoading || !query.trim()}
          className="btn-primary flex items-center justify-center p-3 rounded-xl disabled:opacity-50"
        >
          <Send className="w-4 h-4" />
        </button>
      </form>
    </div>
  );
};
