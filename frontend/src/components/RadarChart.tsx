import React from 'react';
import {
  Radar,
  RadarChart as RechartsRadarChart,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
  ResponsiveContainer,
  Legend,
  Tooltip
} from 'recharts';

interface RadarChartProps {
  player1Name: string;
  player2Name: string;
  data: Array<{
    metric: string;
    [player1: string]: any;
    [player2: string]: any;
  }>;
}

export const RadarChart: React.FC<RadarChartProps> = ({ player1Name, player2Name, data }) => {
  return (
    <div className="w-full h-80 bg-black/20 rounded-xl p-4 border border-white/5">
      <ResponsiveContainer width="100%" height="100%">
        <RechartsRadarChart cx="50%" cy="50%" outerRadius="70%" data={data}>
          <PolarGrid stroke="rgba(255,255,255,0.08)" />
          <PolarAngleAxis dataKey="metric" stroke="rgba(255,255,255,0.6)" tick={{ fontSize: 11 }} />
          <PolarRadiusAxis angle={30} domain={[0, 'auto']} stroke="rgba(255,255,255,0.3)" tick={{ fontSize: 9 }} />
          
          <Radar
            name={player1Name}
            dataKey="p1"
            stroke="#06b6d4"
            fill="#06b6d4"
            fillOpacity={0.25}
          />
          <Radar
            name={player2Name}
            dataKey="p2"
            stroke="#f59e0b"
            fill="#f59e0b"
            fillOpacity={0.25}
          />
          
          <Tooltip 
            contentStyle={{ backgroundColor: '#151c2c', borderColor: 'rgba(255,255,255,0.1)', color: '#fff' }}
            itemStyle={{ color: '#fff' }}
          />
          <Legend wrapperStyle={{ paddingTop: 10, fontSize: 12 }} />
        </RechartsRadarChart>
      </ResponsiveContainer>
    </div>
  );
};
