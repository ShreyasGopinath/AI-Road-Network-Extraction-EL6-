import axios from 'axios';

const api = axios.create({
  baseURL: '/api/v1',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

api.interceptors.response.use(
  (response) => response,
  (error) => {
    console.error('API Error:', error.response?.data || error.message);
    return Promise.reject(error);
  }
);

export interface HealthResponse {
  status: string;
  timestamp: string;
  version: string;
}

export interface ModelInfo {
  model_loaded: boolean;
  model_name?: string;
  checkpoint_path?: string;
  device?: string;
}

export interface PredictResponse {
  success: boolean;
  results: {
    road_pixels: number;
    total_pixels: number;
    road_percentage: number;
    segmentation_path: string;
    overlay_path: string;
  };
  processing_time: number;
}

export interface GraphResponse {
  success: boolean;
  results: {
    num_nodes: number;
    num_edges: number;
    graph_path: string;
    skeleton_stats: {
      total_length: number;
      num_branches: number;
      num_endpoints: number;
    };
  };
  processing_time: number;
}

export interface AnalyticsResponse {
  success: boolean;
  results: {
    connectivity_metrics: {
      num_components: number;
      largest_component_size: number;
      average_degree: number;
    };
    density_metrics: {
      road_density: number;
      edge_density: number;
    };
    tortuosity_metrics: {
      average_tortuosity: number;
      max_tortuosity: number;
    };
  };
  processing_time: number;
}

export interface ShortestPathResponse {
  success: boolean;
  results: {
    path: number[];
    path_length: number;
    path_coordinates: Array<[number, number]>;
  };
  processing_time: number;
}

export const healthAPI = {
  check: () => api.get<HealthResponse>('/health'),
  detailed: () => api.get('/health/detailed'),
};

export const modelAPI = {
  load: (checkpointPath?: string) =>
    api.post<ModelInfo>('/model/load', { checkpoint_path: checkpointPath }),
  info: () => api.get<ModelInfo>('/model/info'),
  checkpoints: () => api.get<{ checkpoints: string[] }>('/model/checkpoints'),
};

export const predictionAPI = {
  predict: (file: File) => {
    const formData = new FormData();
    formData.append('file', file);
    return api.post<PredictResponse>('/predict', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },
};

export const graphAPI = {
  extract: () => api.post<GraphResponse>('/graph'),
};

export const analyticsAPI = {
  compute: () => api.post<AnalyticsResponse>('/analytics'),
  metrics: () => api.get('/analytics/metrics'),
};

export const pathAPI = {
  findShortest: (sourceNode: number, targetNode: number) =>
    api.post<ShortestPathResponse>('/shortest-path', {
      source_node: sourceNode,
      target_node: targetNode,
    }),
  getNodes: () => api.get<{ nodes: number[] }>('/shortest-path/nodes'),
};

export default api;
