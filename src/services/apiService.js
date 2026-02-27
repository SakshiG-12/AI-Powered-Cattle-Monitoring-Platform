import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

// Create axios instance
const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor
api.interceptors.request.use(
  (config) => {
    // Add auth token if available
    const token = localStorage.getItem('authToken');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor
api.interceptors.response.use(
  (response) => {
    return response.data;
  },
  (error) => {
    if (error.response?.status === 401) {
      // Handle unauthorized access
      localStorage.removeItem('authToken');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

const apiService = {
  // Dashboard
  async getDashboardSummary() {
    return api.get('/api/cattle/dashboard/summary');
  },

  // Cattle Management
  async getCattleList(params = {}) {
    return api.get('/api/cattle/', { params });
  },

  async getCattleDetails(cattleId) {
    return api.get(`/api/cattle/${cattleId}`);
  },

  async getMilkHistory(cattleId, days = 30) {
    return api.get(`/api/cattle/${cattleId}/milk-history`, {
      params: { days }
    });
  },

  async getHealthHistory(cattleId, days = 90) {
    return api.get(`/api/cattle/${cattleId}/health-history`, {
      params: { days }
    });
  },

  // Predictions
  async predictMilkYield(cattleId, daysAhead = 7) {
    return api.post(`/api/predictions/yield/${cattleId}`, {
      days_ahead: daysAhead
    });
  },

  async predictDiseaseRisk(cattleId) {
    return api.post(`/api/predictions/disease/${cattleId}`);
  },

  async getBulkYieldPredictions(daysAhead = 7) {
    return api.get('/api/predictions/yield/bulk', {
      params: { days_ahead: daysAhead }
    });
  },

  async getBulkDiseasePredictions() {
    return api.get('/api/predictions/disease/bulk');
  },

  // Data Upload
  async uploadCattleData(file) {
    const formData = new FormData();
    formData.append('file', file);
    return api.post('/api/data/upload/cattle', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
  },

  async uploadMilkData(file) {
    const formData = new FormData();
    formData.append('file', file);
    return api.post('/api/data/upload/milk', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
  },

  async uploadFeedData(file) {
    const formData = new FormData();
    formData.append('file', file);
    return api.post('/api/data/upload/feed', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
  },

  async uploadActivityData(file) {
    const formData = new FormData();
    formData.append('file', file);
    return api.post('/api/data/upload/activity', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
  },

  async uploadHealthData(file) {
    const formData = new FormData();
    formData.append('file', file);
    return api.post('/api/data/upload/health', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
  },

  // Reports
  async generateReport(type, params = {}) {
    return api.post(`/api/reports/${type}`, params);
  },

  // Utility methods
  async checkHealth() {
    return api.get('/health');
  },

  // Error handling helper
  handleError(error) {
    if (error.response) {
      // Server responded with error status
      return error.response.data?.detail || error.response.data?.message || 'An error occurred';
    } else if (error.request) {
      // Request was made but no response received
      return 'Network error. Please check your connection.';
    } else {
      // Something else happened
      return error.message || 'An unexpected error occurred';
    }
  }
};

export default apiService;
