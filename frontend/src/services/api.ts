import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000/api/v1';

export const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to attach JWT token
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
}, (error) => {
  return Promise.reject(error);
});

// Authentication services
export const authAPI = {
  login: async (credentials: URLSearchParams) => {
    const res = await api.post('/auth/login', credentials, {
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' }
    });
    return res.data;
  },
  register: async (data: any) => {
    const res = await api.post('/auth/register', data);
    return res.data;
  },
  getMe: async () => {
    const res = await api.get('/auth/me');
    return res.data;
  },
  getFavorites: async () => {
    const res = await api.get('/auth/me/favorites');
    return res.data;
  },
  addFavorite: async (playerId: string) => {
    const res = await api.post(`/auth/me/favorites/${playerId}`);
    return res.data;
  },
  removeFavorite: async (playerId: string) => {
    const res = await api.delete(`/auth/me/favorites/${playerId}`);
    return res.data;
  }
};

// Match services
export const matchAPI = {
  list: async (params?: { sport?: string; status?: string; team_id?: string }) => {
    const res = await api.get('/matches', { params });
    return res.data;
  },
  getDetails: async (matchId: string) => {
    const res = await api.get(`/matches/${matchId}`);
    return res.data;
  },
  getPrediction: async (matchId: string) => {
    const res = await api.get(`/predictions/${matchId}`);
    return res.data;
  },
  generatePrediction: async (matchId: string) => {
    const res = await api.post(`/predictions/${matchId}/generate`);
    return res.data;
  }
};

// Player services
export const playerAPI = {
  list: async (params?: { sport?: string; search?: string }) => {
    const res = await api.get('/players', { params });
    return res.data;
  },
  getProfile: async (playerId: string) => {
    const res = await api.get(`/players/${playerId}`);
    return res.data;
  },
  compare: async (payload: { player1_id: string; player2_id: string }) => {
    const res = await api.post('/players/compare', payload);
    return res.data;
  }
};

// Team services
export const teamAPI = {
  list: async (params?: { sport?: string; search?: string }) => {
    const res = await api.get('/teams', { params });
    return res.data;
  },
  getProfile: async (teamId: string) => {
    const res = await api.get(`/teams/${teamId}`);
    return res.data;
  }
};

// Analytics services
export const analyticsAPI = {
  leaderboard: async (sport: string, metric: string) => {
    const res = await api.get('/analytics/leaderboard', { params: { sport, metric } });
    return res.data;
  },
  teamRanks: async (sport: string) => {
    const res = await api.get('/analytics/team-ranks', { params: { sport } });
    return res.data;
  }
};

// News services
export const newsAPI = {
  listGrouped: async (category?: string) => {
    const res = await api.get('/news', { params: { category } });
    return res.data;
  }
};

// Chat services
export const chatAPI = {
  sendQuery: async (query: string, history: Array<{ role: string; content: string }>) => {
    const res = await api.post('/chat', { query, history });
    return res.data;
  }
};
