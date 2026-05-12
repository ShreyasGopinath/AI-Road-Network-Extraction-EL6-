import { create } from 'zustand';

interface ProcessingState {
  isProcessing: boolean;
  currentStep: string;
  progress: number;
}

interface ImageData {
  file: File | null;
  preview: string | null;
  segmentationPath: string | null;
  overlayPath: string | null;
  roadPixels?: number;
  roadPercentage?: number;
  imageShape?: number[];
}

interface GraphData {
  numNodes: number;
  numEdges: number;
  graphPath: string | null;
  skeletonStats: {
    totalLength: number;
    numBranches: number;
    numEndpoints: number;
  } | null;
}

interface AnalyticsData {
  connectivity: {
    num_components: number;
    largest_component_size: number;
    average_degree: number;
  } | null;
  density: {
    road_density: number;
    node_density: number;
  } | null;
  tortuosity: {
    average_tortuosity: number;
    max_tortuosity: number;
  } | null;
}

interface AppState {
  modelLoaded: boolean;
  processing: ProcessingState;
  image: ImageData;
  graph: GraphData;
  analytics: AnalyticsData;

  setModelLoaded: (loaded: boolean) => void;
  setProcessing: (processing: Partial<ProcessingState>) => void;
  setImage: (image: Partial<ImageData>) => void;
  setGraph: (graph: Partial<GraphData>) => void;
  setAnalytics: (analytics: Partial<AnalyticsData>) => void;
  reset: () => void;
}

const initialState = {
  modelLoaded: false,
  processing: {
    isProcessing: false,
    currentStep: '',
    progress: 0,
  },
  image: {
    file: null,
    preview: null,
    segmentationPath: null,
    overlayPath: null,
  },
  graph: {
    numNodes: 0,
    numEdges: 0,
    graphPath: null,
    skeletonStats: null,
  },
  analytics: {
    connectivity: null,
    density: null,
    tortuosity: null,
  },
};

export const useAppStore = create<AppState>((set) => ({
  ...initialState,

  setModelLoaded: (loaded) => set({ modelLoaded: loaded }),

  setProcessing: (processing) =>
    set((state) => ({
      processing: { ...state.processing, ...processing },
    })),

  setImage: (image) =>
    set((state) => ({
      image: { ...state.image, ...image },
    })),

  setGraph: (graph) =>
    set((state) => ({
      graph: { ...state.graph, ...graph },
    })),

  setAnalytics: (analytics) =>
    set((state) => ({
      analytics: { ...state.analytics, ...analytics },
    })),

  reset: () => set(initialState),
}));
