import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import GlassPanel from '../components/GlassPanel';
import MetricCard from '../components/MetricCard';
import { useAppStore } from '../store/useAppStore';
import { graphAPI } from '../services/api';
import toast from 'react-hot-toast';

export default function Segment() {
  const navigate = useNavigate();
  const { image, setGraph, setProcessing } = useAppStore();
  const [segmentationImage, setSegmentationImage] = useState<string | null>(null);
  const [overlayImage, setOverlayImage] = useState<string | null>(null);

  useEffect(() => {
    if (!image.file) {
      navigate('/ingest');
      return;
    }

    if (image.segmentationPath) {
      setSegmentationImage(`http://localhost:8001${image.segmentationPath}`);
    }
    if (image.overlayPath) {
      setOverlayImage(`http://localhost:8001${image.overlayPath}`);
    }
  }, [image, navigate]);

  const handleExtractGraph = async () => {
    try {
      setProcessing({ isProcessing: true, currentStep: 'Extracting graph...', progress: 0 });
      toast.loading('Extracting network graph...', { id: 'graph' });

      const response = await graphAPI.extract();

      setGraph({
        numNodes: response.data.results.num_nodes,
        numEdges: response.data.results.num_edges,
        graphPath: response.data.results.graph_path || null,
        skeletonStats: response.data.results.skeleton_stats,
      });

      toast.success('Graph extracted successfully', { id: 'graph' });
      setProcessing({ isProcessing: false, currentStep: '', progress: 100 });

      // Small delay to ensure store is updated before navigation
      setTimeout(() => {
        navigate('/graph');
      }, 100);
    } catch (error: any) {
      console.error('Graph extraction failed:', error);
      toast.error(error.response?.data?.detail || 'Graph extraction failed', { id: 'graph' });
      setProcessing({ isProcessing: false, currentStep: '', progress: 0 });
    }
  };

  if (!image.file) {
    return null;
  }

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <GlassPanel className="p-6">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-headline-md font-headline text-on-surface mb-1">
              Road Segmentation Results
            </h2>
            <p className="text-body-md text-on-surface-variant">
              AI-detected road network from satellite imagery
            </p>
          </div>
          <button
            onClick={handleExtractGraph}
            className="px-6 py-3 bg-primary-container text-on-primary rounded-lg font-semibold hover:bg-primary-fixed transition-colors flex items-center gap-2"
          >
            <span className="material-symbols-outlined">account_tree</span>
            Extract Graph
          </button>
        </div>
      </GlassPanel>

      {/* Metrics */}
      <div className="grid grid-cols-4 gap-4">
        <MetricCard
          icon="image"
          label="IMAGE SIZE"
          value={image.imageShape ? `${image.imageShape[1]}x${image.imageShape[0]}` : 'N/A'}
          color="primary"
        />
        <MetricCard
          icon="polyline"
          label="ROAD PIXELS"
          value={image.roadPixels?.toLocaleString() || 'N/A'}
          color="secondary"
        />
        <MetricCard
          icon="percent"
          label="COVERAGE"
          value={image.roadPercentage?.toFixed(2) || 'N/A'}
          unit="%"
          color="tertiary"
        />
        <MetricCard
          icon="schedule"
          label="PROCESS TIME"
          value="< 1"
          unit="sec"
          color="primary"
        />
      </div>

      {/* Image Comparison */}
      <div className="grid grid-cols-2 gap-6">
        {/* Original */}
        <GlassPanel className="p-6">
          <h3 className="text-headline-md font-headline text-on-surface mb-4 flex items-center gap-2">
            <span className="material-symbols-outlined text-primary-container">
              image
            </span>
            Original Image
          </h3>
          {image.preview && (
            <div className="rounded-lg overflow-hidden border border-outline-variant">
              <img
                src={image.preview}
                alt="Original"
                className="w-full h-auto"
              />
            </div>
          )}
        </GlassPanel>

        {/* Segmentation */}
        <GlassPanel className="p-6">
          <h3 className="text-headline-md font-headline text-on-surface mb-4 flex items-center gap-2">
            <span className="material-symbols-outlined text-secondary-container">
              polyline
            </span>
            Segmentation Mask
          </h3>
          {segmentationImage ? (
            <div className="rounded-lg overflow-hidden border border-outline-variant">
              <img
                src={segmentationImage}
                alt="Segmentation"
                className="w-full h-auto"
              />
            </div>
          ) : (
            <div className="border-2 border-dashed border-outline-variant rounded-lg p-12 flex flex-col items-center justify-center h-96">
              <span className="material-symbols-outlined text-6xl text-on-surface-variant mb-4 animate-pulse">
                hourglass_empty
              </span>
              <p className="text-body-md text-on-surface-variant">
                Processing...
              </p>
            </div>
          )}
        </GlassPanel>
      </div>

      {/* Overlay */}
      {overlayImage && (
        <GlassPanel className="p-6">
          <h3 className="text-headline-md font-headline text-on-surface mb-4 flex items-center gap-2">
            <span className="material-symbols-outlined text-tertiary-container">
              layers
            </span>
            Overlay Visualization
          </h3>
          <div className="rounded-lg overflow-hidden border border-outline-variant max-w-3xl mx-auto">
            <img
              src={overlayImage}
              alt="Overlay"
              className="w-full h-auto"
            />
          </div>
        </GlassPanel>
      )}

      {/* Next Steps */}
      <GlassPanel className="p-6">
        <h3 className="text-headline-md font-headline text-on-surface mb-4">
          Next Steps
        </h3>
        <div className="flex gap-4">
          <button
            onClick={() => navigate('/ingest')}
            className="flex-1 glass-card p-4 rounded-lg hover:glow-active transition-all text-left group"
          >
            <span className="material-symbols-outlined text-2xl text-on-surface-variant mb-2 block">
              upload_file
            </span>
            <p className="text-body-md font-semibold text-on-surface">
              Process Another Image
            </p>
          </button>
          <button
            onClick={handleExtractGraph}
            className="flex-1 glass-card p-4 rounded-lg hover:glow-active transition-all text-left group"
          >
            <span className="material-symbols-outlined text-2xl text-primary-container mb-2 block">
              account_tree
            </span>
            <p className="text-body-md font-semibold text-on-surface">
              Extract Network Graph
            </p>
          </button>
        </div>
      </GlassPanel>
    </div>
  );
}
