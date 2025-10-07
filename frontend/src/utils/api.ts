import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor
api.interceptors.request.use(
  (config) => {
    console.log(`Making ${config.method?.toUpperCase()} request to ${config.url}`);
    return config;
  },
  (error) => {
    console.error('Request error:', error);
    return Promise.reject(error);
  }
);

// Response interceptor
api.interceptors.response.use(
  (response) => {
    console.log(`Response from ${response.config.url}:`, response.status);
    return response;
  },
  (error) => {
    console.error('Response error:', error);
    if (error.response?.status === 401) {
      // Handle unauthorized access
      console.error('Unauthorized access');
    }
    return Promise.reject(error);
  }
);

export interface QueryRequest {
  query: string;
  sources?: string[];
  context?: Record<string, any>;
}

export interface QueryResponse {
  query: string;
  answer: string;
  sources_used: string[];
  confidence: number;
  processing_time: number;
  metadata?: Record<string, any>;
}

export interface ProcessingRequest {
  data: string | Record<string, any> | any[];
  data_type: string;
  generate_report?: boolean;
  report_type?: string;
}

export interface ProcessingResponse {
  success: boolean;
  processed_data?: Record<string, any>;
  metadata?: Record<string, any>;
  report?: string;
  processing_time: number;
  error?: string;
}

export interface DataSourceRequest {
  name: string;
  source_type: string;
  config: Record<string, any>;
}

export interface AnalyticsResponse {
  total_queries: number;
  successful_queries: number;
  failed_queries: number;
  average_processing_time: number;
  most_used_sources: Array<{
    sources: string[];
    count: number;
  }>;
  query_trends: Array<{
    date: string;
    count: number;
  }>;
  timestamp: string;
}

export const apiService = {
  // Health check
  async healthCheck(): Promise<{ status: string }> {
    const response = await api.get('/health');
    return response.data;
  },

  // Query processing
  async processQuery(request: QueryRequest): Promise<QueryResponse> {
    const response = await api.post('/api/query', request);
    return response.data;
  },

  // Data processing
  async processData(request: ProcessingRequest): Promise<ProcessingResponse> {
    const response = await api.post('/api/process-data', request);
    return response.data;
  },

  // Data sources
  async listDataSources(): Promise<{ sources: any[] }> {
    const response = await api.get('/api/sources');
    return response.data;
  },

  async registerDataSource(request: DataSourceRequest): Promise<any> {
    const response = await api.post('/api/sources', request);
    return response.data;
  },

  // Analytics
  async getAnalytics(): Promise<AnalyticsResponse> {
    const response = await api.get('/api/analytics');
    return response.data;
  },

  // Conversation history
  async getConversationHistory(): Promise<{ history: any[] }> {
    const response = await api.get('/api/conversation-history');
    return response.data;
  },

  async clearConversationHistory(): Promise<{ message: string }> {
    const response = await api.delete('/api/conversation-history');
    return response.data;
  },

  // Export data
  async exportData(exportType: string): Promise<any> {
    const response = await api.get(`/api/export/${exportType}`);
    return response.data;
  },
};

export default api;
