import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Health check
export const healthCheck = async () => {
  const response = await api.get('/health');
  return response.data;
};

// Get model info
export const getModelInfo = async () => {
  const response = await api.get('/model/info');
  return response.data;
};

// Get monitored events
export const getEvents = async () => {
  const response = await api.get('/api/events');
  return response.data;
};

// Upload audio file
export const uploadAudio = async (file, sessionId = null, preferences = null) => {
  const formData = new FormData();
  formData.append('file', file);

  const params = {};
  if (sessionId) params.session_id = sessionId;
  if (preferences) params.preferences = JSON.stringify(preferences);

  const response = await api.post('/api/audio/upload', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
    params,
  });
  return response.data;
};

// Get alerts
export const getAlerts = async (skip = 0, limit = 100, unreadOnly = false) => {
  const response = await api.get('/api/alerts', {
    params: { skip, limit, unread_only: unreadOnly },
  });
  return response.data;
};

// Get single alert
export const getAlert = async (alertId) => {
  const response = await api.get(`/api/alerts/${alertId}`);
  return response.data;
};

// Mark alert as read
export const markAlertRead = async (alertId) => {
  const response = await api.patch(`/api/alerts/${alertId}/read`);
  return response.data;
};

// Get history
export const getHistory = async (skip = 0, limit = 100) => {
  const response = await api.get('/api/history', {
    params: { skip, limit },
  });
  return response.data;
};

// Get history entry
export const getHistoryEntry = async (historyId) => {
  const response = await api.get(`/api/history/${historyId}`);
  return response.data;
};

// Get preferences
export const getPreferences = async () => {
  const response = await api.get('/api/preferences');
  return response.data;
};

// Update preferences
export const updatePreferences = async (preferences) => {
  const response = await api.put('/api/preferences', preferences);
  return response.data;
};

// Reset session
export const resetSession = async (sessionId) => {
  const response = await api.delete(`/api/session/${sessionId}`);
  return response.data;
};

export default api;
