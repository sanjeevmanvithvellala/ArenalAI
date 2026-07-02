import React from 'react';
import {
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  ReferenceLine
} from 'recharts';

interface MomentumChartProps {
  data: Array<{
    minute?: number;
    over?: number;
    value: number;
  }>;
  sport: string;
}

export const MomentumChart: React.FC<MomentumChartProps> = ({ data, sport }) => {
  const timeKey = sport.toLowerCase() === 'football' ? 'minute' : 'over';

  return (
    <div className="w-full h-64 bg-black/20 rounded-xl p-4 border border-white/5">
      <ResponsiveContainer width="100%" height="100%">
        <AreaChart
          data={data}
          margin={{ top: 10, right: 10, left: -20, bottom: 0 }}
        >
          <defs>
            <linearGradient id="colorMomentum" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor="#06b6d4" stopOpacity={0.4}/>
              <stop offset="95%" stopColor="#06b6d4" stopOpacity={0}/>
            </linearGradient>
          </defs>
          <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
          <XAxis 
            dataKey={timeKey} 
            stroke="rgba(255,255,255,0.4)" 
            tick={{ fontSize: 10 }}
            label={{ value: sport.toLowerCase() === 'football' ? 'Match Minute' : 'Overs Played', position: 'insideBottom', offset: -5, fill: 'rgba(255,255,255,0.4)', fontSize: 10 }}
          />
          <YAxis 
            domain={[-50, 50]} 
            stroke="rgba(255,255,255,0.4)" 
            tick={{ fontSize: 10 }}
          />
          <Tooltip
            contentStyle={{ backgroundColor: '#151c2c', borderColor: 'rgba(255,255,255,0.1)', color: '#fff' }}
            labelFormatter={(value) => `${sport.toLowerCase() === 'football' ? 'Min' : 'Over'} ${value}`}
            formatter={(value) => [`${Number(value) > 0 ? 'Home' : 'Away'} Advantage (${value})`, 'Momentum']}
          />
          <ReferenceLine y={0} stroke="rgba(255,255,255,0.15)" strokeDasharray="3 3" />
          <Area
            type="monotone"
            dataKey="value"
            stroke="#06b6d4"
            fillOpacity={1}
            fill="url(#colorMomentum)"
          />
        </AreaChart>
      </ResponsiveContainer>
    </div>
  );
};
