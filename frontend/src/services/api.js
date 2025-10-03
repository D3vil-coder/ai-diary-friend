// api.js
// This file configures the Axios instance for making API requests to the backend.

import axios from 'axios';

// --- API Configuration ---
const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api/v1';

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000, // 30 seconds
  headers: {
    'Content-Type': 'application/json',
  }
});

// --- Interceptors ---
// Log requests and responses for debugging purposes.
api.interceptors.request.use(
  (config) => {
    console.log(`API Request: ${config.method?.toUpperCase()} ${config.url}`);
    return config;
  },
  (error) => {
    console.error('API Request Error:', error);
    return Promise.reject(error);
  }
);

api.interceptors.response.use(
  (response) => {
    console.log(`API Response: ${response.status} ${response.config.url}`);
    return response.data;
  },
  (error) => {
    console.error('API Response Error:', error.response?.data || error.message);
    // Handle specific error cases here.
    throw error;
  }
);

// --- API Endpoints ---

// Chat
export const createChatSession = async (sessionData) => await api.post('/chat/sessions', sessionData);
export const createOrGetUser = async (userData) => await api.post('/chat/users', userData);
export const getChatSessions = async (userId) => await api.get(`/chat/sessions/${userId}`);
export const sendChatMessage = async (messageData) => await api.post('/chat/message', messageData);
export const getChatHistory = async (sessionId, limit = 50) => await api.get(`/chat/history/${sessionId}?limit=${limit}`);

// Insights
export const generateWeeklyInsights = async (userId) => await api.post('/insights/weekly', { user_id: userId, period: 'weekly' });
export const generateMonthlyInsights = async (userId) => await api.post('/insights/monthly', { user_id: userId, period: 'monthly' });
export const generateAllTimeInsights = async (userId) => await api.post('/insights/all', { user_id: userId });
export const generateCustomRangeInsights = async (userId, startDate, endDate) => await api.post('/insights/custom', { user_id: userId, start_date: startDate, end_date: endDate });
export const getInsightsHistory = async (userId, limit = 10) => await api.get(`/insights/history/${userId}?limit=${limit}`);
export const getEmotionalPatterns = async (userId, period = 'weekly') => await api.get(`/insights/patterns/${userId}?period=${period}`);

// Diary
export const createDiaryEntry = async (entryData) => await api.post('/diary/entry', entryData);
export const getDiaryEntries = async (userId, limit = 20, daysBack = 30) => await api.get(`/diary/entries/${userId}?limit=${limit}&days_back=${daysBack}`);

// Logs
export const getLogs = async (limit = 100) => await api.get(`/logs?limit=${limit}`);

export default api;