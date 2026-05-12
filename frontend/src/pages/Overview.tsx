import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import GlassPanel from '../components/GlassPanel';
import MetricCard from '../components/MetricCard';
import { healthAPI, modelAPI } from '../services/api';
import { useAppStore } from '../store/useAppStore';
import toast from 'react-hot-toast';

export default function Overview() {
  const navigate = useNavigate();
  const { modelLoaded, setModelLoaded } = useAppStore();
  const [systemHealth, setSystemHealth] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadSystemStatus();
  }, []);

  const loadSystemStatus = async () => {
    try {
      const [healthRes, modelRes] = await Promise.all([
        healthAPI.detailed(),
        modelAPI.info(),
      ]);

      setSystemHealth(healthRes.data);
      setModelLoaded(modelRes.data.status === 'loaded');
    } catch (error) {
      console.error('Failed to load system status:', error);
      toast.error('Failed to load system status');
    } finally {
      setLoading(false);
    }
  };

  const handleLoadModel = async () => {
    try {
      toast.loading('Loading model...', { id: 'model-load' });
      await modelAPI.load();
      setModelLoaded(true);
      toast.success('Model loaded successfully', { id: 'model-load' });
      loadSystemStatus();
    } catch (error) {
      toast.error('Failed to load model', { id: 'model-load' });
    }
  };

  return (
    <div className="p-6 space-y-6">
      {/* Hero Section */}
      <GlassPanel className="p-8">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-display-lg font-headline text-primary mb-2">
              Road Network Extraction
            </h1>
            <p className="text-body-md text-on-surface-variant max-w-2xl">
              AI-powered satellite imagery analysis for automated road network detection,
              graph extraction, and geospatial analytics.
            </p>
          </div>
          <div className="flex gap-3">
            {!modelLoaded && (
              <button
                onClick={handleLoadModel}
                className="px-6 py-3 bg-primary-container text-on-primary rounded-lg font-semibold hover:bg-primary-fixed transition-colors flex items-center gap-2"
              >
                <span className="material-symbols-outlined">download</span>
                Load Model
              </button>
            )}
            <button
              onClick={() => navigate('/ingest')}
              className="px-6 py-3 bg-secondary-container text-on-secondary rounded-lg font-semibold hover:bg-secondary-fixed transition-colors flex items-center gap-2"
            >
              <span className="material-symbols-outlined">upload_file</span>
              Start Processing
            </button>
          </div>
        </div>
      </GlassPanel>

      {/* System Status */}
      <div className="grid grid-cols-4 gap-4">
        <MetricCard
          icon="memory"
          label="MODEL STATUS"
          value={modelLoaded ? 'Loaded' : 'Not Loaded'}
          color={modelLoaded ? 'tertiary' : 'primary'}
        />
        <MetricCard
          icon="speed"
          label="SYSTEM HEALTH"
          value={systemHealth?.status || 'Unknown'}
          color="secondary"
        />
        <MetricCard
          icon="storage"
          label="MEMORY USAGE"
          value={systemHealth?.memory_usage_mb?.toFixed(0) || '0'}
          unit="MB"
          color="primary"
        />
        <MetricCard
          icon="schedule"
          label="UPTIME"
          value={systemHealth?.uptime_seconds ? Math.floor(systemHealth.uptime_seconds / 60) : '0'}
          unit="min"
          color="tertiary"
        />
      </div>

      {/* Quick Actions */}
      <GlassPanel className="p-6">
        <h3 className="text-headline-md font-headline text-on-surface mb-4 flex items-center gap-2">
          <span className="material-symbols-outlined text-primary-container">
            bolt
          </span>
          Quick Actions
        </h3>
        <div className="grid grid-cols-3 gap-4">
          <button
            onClick={() => navigate('/ingest')}
            className="glass-card p-6 rounded-lg hover:glow-active transition-all text-left group"
          >
            <span className="material-symbols-outlined text-4xl text-primary-container mb-3 block group-hover:scale-110 transition-transform">
              upload_file
            </span>
            <h4 className="text-body-md font-semibold text-on-surface mb-1">
              Upload Image
            </h4>
            <p className="text-data-sm text-on-surface-variant">
              Start by uploading satellite imagery
            </p>
          </button>

          <button
            onClick={() => navigate('/segment')}
            className="glass-card p-6 rounded-lg hover:glow-active transition-all text-left group"
          >
            <span className="material-symbols-outlined text-4xl text-secondary-container mb-3 block group-hover:scale-110 transition-transform">
              polyline
            </span>
            <h4 className="text-body-md font-semibold text-on-surface mb-1">
              Segment Roads
            </h4>
            <p className="text-data-sm text-on-surface-variant">
              Extract road networks from imagery
            </p>
          </button>

          <button
            onClick={() => navigate('/insights')}
            className="glass-card p-6 rounded-lg hover:glow-active transition-all text-left group"
          >
            <span className="material-symbols-outlined text-4xl text-tertiary-container mb-3 block group-hover:scale-110 transition-transform">
              analytics
            </span>
            <h4 className="text-body-md font-semibold text-on-surface mb-1">
              View Analytics
            </h4>
            <p className="text-data-sm text-on-surface-variant">
              Analyze network metrics and insights
            </p>
          </button>
        </div>
      </GlassPanel>

      {/* Recent Activity */}
      <GlassPanel className="p-6">
        <h3 className="text-headline-md font-headline text-on-surface mb-4 flex items-center gap-2">
          <span className="material-symbols-outlined text-primary-container">
            history
          </span>
          Processing Pipeline
        </h3>
        <div className="space-y-3">
          {[
            { step: 'Data Ingestion', icon: 'upload_file', status: 'ready' },
            { step: 'Road Segmentation', icon: 'polyline', status: 'pending' },
            { step: 'Graph Extraction', icon: 'account_tree', status: 'pending' },
            { step: 'Analytics Computation', icon: 'analytics', status: 'pending' },
            { step: 'Export Results', icon: 'download', status: 'pending' },
          ].map((item, idx) => (
            <div
              key={idx}
              className="flex items-center gap-4 p-4 glass-card rounded-lg"
            >
              <span className="material-symbols-outlined text-2xl text-on-surface-variant">
                {item.icon}
              </span>
              <span className="flex-1 text-body-md text-on-surface">
                {item.step}
              </span>
              <span
                className={`text-label-caps px-3 py-1 rounded-full ${
                  item.status === 'ready'
                    ? 'bg-tertiary-container/20 text-tertiary-container'
                    : 'bg-surface-container-high text-on-surface-variant'
                }`}
              >
                {item.status}
              </span>
            </div>
          ))}
        </div>
      </GlassPanel>
    </div>
  );
}
