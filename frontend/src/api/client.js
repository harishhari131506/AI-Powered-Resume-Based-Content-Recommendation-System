/**
 * API Client for Content Recommendation System
 * Handles all API calls to the FastAPI backend
 */
import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

// Create axios instance with default config
const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor for logging
apiClient.interceptors.request.use(
  (config) => {
    console.log(`API Request: ${config.method.toUpperCase()} ${config.url}`);
    return config;
  },
  (error) => {
    console.error('API Request Error:', error);
    return Promise.reject(error);
  }
);

// Response interceptor for error handling
apiClient.interceptors.response.use(
  (response) => {
    return response;
  },
  (error) => {
    if (error.response) {
      // Server responded with error status
      console.error('API Error Response:', error.response.data);
    } else if (error.request) {
      // Request made but no response
      console.error('API No Response:', error.request);
    } else {
      // Something else happened
      console.error('API Error:', error.message);
    }
    return Promise.reject(error);
  }
);

/**
 * Upload resume and extract skills
 * @param {File} file - PDF file
 * @param {string} preferences - Comma-separated user preferences
 * @returns {Promise} - Response with skills and suggestions
 */
export const uploadResume = async (file, preferences = '') => {
  const formData = new FormData();
  formData.append('file', file);
  if (preferences) {
    formData.append('preferences', preferences);
  }

  const response = await apiClient.post('/api/upload-resume', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });

  return response.data;
};

/**
 * Get personalized recommendations
 * @returns {Promise} - Response with curated recommendations
 */
export const getRecommendations = async () => {
  const response = await apiClient.get('/api/recommendations');
  return response.data;
};

/**
 * Submit feedback on a recommendation
 * @param {string} recommendationId - ID of the recommendation
 * @param {string} action - 'like', 'dislike', or 'save'
 * @returns {Promise} - Response with success status
 */
export const submitFeedback = async (recommendationId, action) => {
  const response = await apiClient.post('/api/feedback', {
    recommendation_id: recommendationId,
    action: action,
  });

  return response.data;
};

/**
 * Update user preferences
 * @param {Array} preferences - Array of preference strings
 * @returns {Promise} - Response with success status
 */
export const updatePreferences = async (preferences) => {
  const response = await apiClient.post('/api/preferences', {
    preferences: preferences,
  });

  return response.data;
};

/**
 * Get current session data
 * @returns {Promise} - Session data
 */
export const getSession = async () => {
  const response = await apiClient.get('/api/session');
  return response.data;
};

export default apiClient;

