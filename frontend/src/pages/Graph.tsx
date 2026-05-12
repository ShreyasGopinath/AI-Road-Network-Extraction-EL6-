import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import GlassPanel from '../components/GlassPanel';
import MetricCard from '../components/MetricCard';
import { useAppStore } from '../store/useAppStore';
import { analyticsAPI } from '../services/api';
import toast from 'react-hot-toast';

export default function Graph() {
  const navigate = useNavigate();
  const { graph, setAnalytics, setProcessing } = useAppStore();
  const [graphImage, setGraphImage] = useState<string | null>(null);

  useEffect(() => {
    if (graph.graphPath) {
      setGraphImage(`http://localhost:8001${graph.graphPath}`);
    }
  }, [graph]);

  const handleComputeAnalytics = async () => {
    try {
      setProcessing({ isProcessing: true, currentStep: 'Computing analytics...', progress: 0 });
      toast.loading('Computing network analytics...', { id: 'analytics' });

      const response = await analyticsAPI.compute();

      setAnalytics({
        connectivity: response.data.results.connectivity_metrics,
        density: response.data.results.density_metrics,
        tortuosity: response.data.results.tortuosity_metrics,
      });

      toast.success('Analytics computed successfully', { id: 'analytics' });
      setProcessing({ isProcessing: false, currentStep: '', progress: 100 });

      navigate('/insights');
    } catch (error: any) {
      console.error('Analytics computation failed:', error);
      toast.error(error.response?.data?.detail || 'Analytics computation failed', { id: 'analytics' });
      setProcessing({ isProcessing: false, currentStep: '', progress: 0 });
    }
  };

  // Always render the page, show loading states for missing data
  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <GlassPanel className="p-6">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-headline-md font-headline text-on-surface mb-1">
              Network Graph Extraction
            </h2>
            <p className="text-body-md text-on-surface-variant">
              Topological representation of the road network
            </p>
          </div>
          <button
            onClick={handleComputeAnalytics}
            className="px-6 py-3 bg-primary-container text-on-primary rounded-lg font-semibold hover:bg-primary-fixed transition-colors flex items-center gap-2"
          >
            <span className="material-symbols-outlined">analytics</span>
            Compute Analytics
          </button>
        </div>
      </GlassPanel>

      {/* Graph Metrics */}
      <div className="grid grid-cols-4 gap-4">
        <MetricCard
          icon="hub"
          label="NODES"
          value={graph.numNodes}
          color="primary"
        />
        <MetricCard
          icon="timeline"
          label="EDGES"
          value={graph.numEdges}
          color="secondary"
        />
        <MetricCard
          icon="fork_right"
          label="BRANCHES"
          value={graph.skeletonStats?.numBranches || 0}
          color="tertiary"
        />
        <MetricCard
          icon="straighten"
          label="TOTAL LENGTH"
          value={(graph.skeletonStats?.totalLength || 0).toFixed(0)}
          unit="px"
          color="primary"
        />
      </div>

      {/* Graph Visualization */}
      <GlassPanel className="p-6">
        <h3 className="text-headline-md font-headline text-on-surface mb-4 flex items-center gap-2">
          <span className="material-symbols-outlined text-primary-container">
            account_tree
          </span>
          Network Graph
        </h3>
        {graphImage ? (
          <div className="rounded-lg overflow-hidden border border-outline-variant">
            <img
              src={graphImage}
              alt="Network Graph"
              className="w-full h-auto"
            />
          </div>
        ) : (
          <div className="border-2 border-dashed border-outline-variant rounded-lg p-12 flex flex-col items-center justify-center h-96">
            <span className="material-symbols-outlined text-6xl text-on-surface-variant mb-4 animate-pulse">
              hourglass_empty
            </span>
            <p className="text-body-md text-on-surface-variant">
              Loading graph...
            </p>
          </div>
        )}
      </GlassPanel>

      {/* Graph Properties */}
      <div className="grid grid-cols-2 gap-6">
        <GlassPanel className="p-6">
          <h3 className="text-headline-md font-headline text-on-surface mb-4 flex items-center gap-2">
            <span className="material-symbols-outlined text-secondary-container">
              info
            </span>
            Topology Information
          </h3>
          <div className="space-y-3">
            {[
              { label: 'Total Nodes', value: graph.numNodes, icon: 'hub' },
              { label: 'Total Edges', value: graph.numEdges, icon: 'timeline' },
              { label: 'Branch Points', value: graph.skeletonStats?.numBranches || 0, icon: 'fork_right' },
              { label: 'Endpoints', value: graph.skeletonStats?.numEndpoints || 0, icon: 'location_on' },
            ].map((item, idx) => (
              <div key={idx} className="flex items-center justify-between p-3 glass-card rounded-lg">
                <div className="flex items-center gap-3">
                  <span className="material-symbols-outlined text-on-surface-variant">
                    {item.icon}
                  </span>
                  <span className="text-body-md text-on-surface">{item.label}</span>
                </div>
                <span className="text-data-lg font-data text-primary-container">
                  {item.value}
                </span>
              </div>
            ))}
          </div>
        </GlassPanel>

        <GlassPanel className="p-6">
          <h3 className="text-headline-md font-headline text-on-surface mb-4 flex items-center gap-2">
            <span className="material-symbols-outlined text-tertiary-container">
              straighten
            </span>
            Skeleton Statistics
          </h3>
          <div className="space-y-3">
            {[
              {
                label: 'Total Length',
                value: (graph.skeletonStats?.totalLength || 0).toFixed(2),
                unit: 'px',
                icon: 'straighten'
              },
              {
                label: 'Avg Edge Length',
                value: graph.numEdges > 0
                  ? ((graph.skeletonStats?.totalLength || 0) / graph.numEdges).toFixed(2)
                  : '0',
                unit: 'px',
                icon: 'show_chart'
              },
              {
                label: 'Connectivity',
                value: graph.numNodes > 0
                  ? (graph.numEdges / graph.numNodes).toFixed(2)
                  : '0',
                unit: 'ratio',
                icon: 'device_hub'
              },
            ].map((item, idx) => (
              <div key={idx} className="flex items-center justify-between p-3 glass-card rounded-lg">
                <div className="flex items-center gap-3">
                  <span className="material-symbols-outlined text-on-surface-variant">
                    {item.icon}
                  </span>
                  <span className="text-body-md text-on-surface">{item.label}</span>
                </div>
                <div className="text-right">
                  <span className="text-data-lg font-data text-primary-container">
                    {item.value}
                  </span>
                  <span className="text-data-sm text-on-surface-variant ml-1">
                    {item.unit}
                  </span>
                </div>
              </div>
            ))}
          </div>
        </GlassPanel>
      </div>

      {/* Next Steps */}
      <GlassPanel className="p-6">
        <h3 className="text-headline-md font-headline text-on-surface mb-4">
          Next Steps
        </h3>
        <div className="flex gap-4">
          <button
            onClick={() => navigate('/segment')}
            className="flex-1 glass-card p-4 rounded-lg hover:glow-active transition-all text-left group"
          >
            <span className="material-symbols-outlined text-2xl text-on-surface-variant mb-2 block">
              arrow_back
            </span>
            <p className="text-body-md font-semibold text-on-surface">
              Back to Segmentation
            </p>
          </button>
          <button
            onClick={handleComputeAnalytics}
            className="flex-1 glass-card p-4 rounded-lg hover:glow-active transition-all text-left group"
          >
            <span className="material-symbols-outlined text-2xl text-primary-container mb-2 block">
              analytics
            </span>
            <p className="text-body-md font-semibold text-on-surface">
              Compute Network Analytics
            </p>
          </button>
        </div>
      </GlassPanel>
    </div>
  );
}
