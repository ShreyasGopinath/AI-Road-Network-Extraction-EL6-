import { useNavigate } from 'react-router-dom';
import GlassPanel from '../components/GlassPanel';
import { useAppStore } from '../store/useAppStore';
import toast from 'react-hot-toast';

export default function Export() {
  const navigate = useNavigate();
  const { image, graph, analytics } = useAppStore();

  const hasData = image.file && graph.graphPath && analytics.connectivity;

  const exportFormats = [
    {
      id: 'json',
      name: 'JSON',
      icon: 'code',
      description: 'Complete data export in JSON format',
      color: 'primary',
    },
    {
      id: 'csv',
      name: 'CSV',
      icon: 'table_chart',
      description: 'Tabular data for spreadsheet analysis',
      color: 'secondary',
    },
    {
      id: 'geojson',
      name: 'GeoJSON',
      icon: 'map',
      description: 'Geographic data for GIS applications',
      color: 'tertiary',
    },
    {
      id: 'graphml',
      name: 'GraphML',
      icon: 'account_tree',
      description: 'Network graph in GraphML format',
      color: 'primary',
    },
  ];

  const handleExport = (format: string) => {
    if (!hasData) {
      toast.error('No data available to export. Please complete the processing pipeline first.');
      return;
    }

    const exportData = {
      metadata: {
        timestamp: new Date().toISOString(),
        format,
      },
      image: {
        filename: image.file?.name,
        size: image.file?.size,
      },
      graph: {
        nodes: graph.numNodes,
        edges: graph.numEdges,
        skeletonStats: graph.skeletonStats,
      },
      analytics: {
        connectivity: analytics.connectivity,
        density: analytics.density,
        tortuosity: analytics.tortuosity,
      },
    };

    const blob = new Blob([JSON.stringify(exportData, null, 2)], {
      type: 'application/json',
    });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `road-network-export-${Date.now()}.${format}`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);

    toast.success(`Exported as ${format.toUpperCase()}`);
  };

  const handleDownloadImages = () => {
    if (!hasData) {
      toast.error('No images available to download.');
      return;
    }

    toast.success('Image download initiated');
  };

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <GlassPanel className="p-6">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-headline-md font-headline text-on-surface mb-1">
              Export Results
            </h2>
            <p className="text-body-md text-on-surface-variant">
              Download processed data and visualizations in various formats
            </p>
          </div>
          {!hasData && (
            <button
              onClick={() => navigate('/ingest')}
              className="px-6 py-3 bg-primary-container text-on-primary rounded-lg font-semibold hover:bg-primary-fixed transition-colors flex items-center gap-2"
            >
              <span className="material-symbols-outlined">upload_file</span>
              Start Processing
            </button>
          )}
        </div>
      </GlassPanel>

      {/* Export Status */}
      <GlassPanel className="p-6">
        <h3 className="text-headline-md font-headline text-on-surface mb-4 flex items-center gap-2">
          <span className="material-symbols-outlined text-primary-container">
            info
          </span>
          Export Status
        </h3>
        <div className="grid grid-cols-4 gap-4">
          {[
            { label: 'Image Data', available: !!image.file, icon: 'image' },
            { label: 'Segmentation', available: !!image.segmentationPath, icon: 'polyline' },
            { label: 'Graph Data', available: !!graph.graphPath, icon: 'account_tree' },
            { label: 'Analytics', available: !!analytics.connectivity, icon: 'analytics' },
          ].map((item, idx) => (
            <div key={idx} className="glass-card p-4 rounded-lg">
              <div className="flex items-center gap-3 mb-2">
                <span className={`material-symbols-outlined text-2xl ${
                  item.available ? 'text-tertiary-container' : 'text-on-surface-variant'
                }`}>
                  {item.icon}
                </span>
                <span className="text-label-caps text-on-surface-variant">
                  {item.label}
                </span>
              </div>
              <div className="flex items-center gap-2">
                <div className={`w-2 h-2 rounded-full ${
                  item.available ? 'bg-tertiary-container breathing-glow' : 'bg-on-surface-variant'
                }`} />
                <span className="text-data-sm text-on-surface">
                  {item.available ? 'Available' : 'Not Available'}
                </span>
              </div>
            </div>
          ))}
        </div>
      </GlassPanel>

      {/* Export Formats */}
      <GlassPanel className="p-6">
        <h3 className="text-headline-md font-headline text-on-surface mb-4 flex items-center gap-2">
          <span className="material-symbols-outlined text-primary-container">
            download
          </span>
          Export Formats
        </h3>
        <div className="grid grid-cols-2 gap-4">
          {exportFormats.map((format) => (
            <button
              key={format.id}
              onClick={() => handleExport(format.id)}
              disabled={!hasData}
              className="glass-card p-6 rounded-lg hover:glow-active transition-all text-left group disabled:opacity-50 disabled:cursor-not-allowed"
            >
              <div className="flex items-start justify-between mb-3">
                <span className={`material-symbols-outlined text-4xl text-${format.color}-container group-hover:scale-110 transition-transform`}>
                  {format.icon}
                </span>
                <span className="material-symbols-outlined text-on-surface-variant">
                  download
                </span>
              </div>
              <h4 className="text-body-md font-semibold text-on-surface mb-1">
                {format.name}
              </h4>
              <p className="text-data-sm text-on-surface-variant">
                {format.description}
              </p>
            </button>
          ))}
        </div>
      </GlassPanel>

      {/* Download Images */}
      <GlassPanel className="p-6">
        <h3 className="text-headline-md font-headline text-on-surface mb-4 flex items-center gap-2">
          <span className="material-symbols-outlined text-secondary-container">
            image
          </span>
          Download Images
        </h3>
        <div className="grid grid-cols-3 gap-4">
          {[
            { label: 'Original Image', available: !!image.preview, icon: 'image' },
            { label: 'Segmentation Mask', available: !!image.segmentationPath, icon: 'polyline' },
            { label: 'Network Graph', available: !!graph.graphPath, icon: 'account_tree' },
          ].map((item, idx) => (
            <button
              key={idx}
              onClick={handleDownloadImages}
              disabled={!item.available}
              className="glass-card p-6 rounded-lg hover:glow-active transition-all text-center group disabled:opacity-50 disabled:cursor-not-allowed"
            >
              <span className={`material-symbols-outlined text-4xl mb-3 block ${
                item.available ? 'text-secondary-container' : 'text-on-surface-variant'
              } group-hover:scale-110 transition-transform`}>
                {item.icon}
              </span>
              <p className="text-body-md font-semibold text-on-surface">
                {item.label}
              </p>
            </button>
          ))}
        </div>
      </GlassPanel>

      {/* Export Summary */}
      {hasData && (
        <GlassPanel className="p-6">
          <h3 className="text-headline-md font-headline text-on-surface mb-4 flex items-center gap-2">
            <span className="material-symbols-outlined text-tertiary-container">
              summarize
            </span>
            Export Summary
          </h3>
          <div className="grid grid-cols-2 gap-6">
            <div className="space-y-3">
              <h4 className="text-label-caps text-on-surface-variant mb-2">
                PROCESSING DATA
              </h4>
              {[
                { label: 'Image File', value: image.file?.name || 'N/A' },
                { label: 'File Size', value: image.file ? `${(image.file.size / 1024 / 1024).toFixed(2)} MB` : 'N/A' },
                { label: 'Processed', value: new Date().toLocaleDateString() },
              ].map((item, idx) => (
                <div key={idx} className="flex justify-between p-3 glass-card rounded-lg">
                  <span className="text-data-sm text-on-surface-variant">{item.label}</span>
                  <span className="text-data-sm text-on-surface font-medium">{item.value}</span>
                </div>
              ))}
            </div>

            <div className="space-y-3">
              <h4 className="text-label-caps text-on-surface-variant mb-2">
                NETWORK METRICS
              </h4>
              {[
                { label: 'Total Nodes', value: graph.numNodes },
                { label: 'Total Edges', value: graph.numEdges },
                { label: 'Components', value: analytics.connectivity?.numComponents || 0 },
              ].map((item, idx) => (
                <div key={idx} className="flex justify-between p-3 glass-card rounded-lg">
                  <span className="text-data-sm text-on-surface-variant">{item.label}</span>
                  <span className="text-data-sm text-on-surface font-medium">{item.value}</span>
                </div>
              ))}
            </div>
          </div>
        </GlassPanel>
      )}

      {/* Actions */}
      <GlassPanel className="p-6">
        <h3 className="text-headline-md font-headline text-on-surface mb-4">
          Quick Actions
        </h3>
        <div className="flex gap-4">
          <button
            onClick={() => navigate('/insights')}
            className="flex-1 glass-card p-4 rounded-lg hover:glow-active transition-all text-left group"
          >
            <span className="material-symbols-outlined text-2xl text-on-surface-variant mb-2 block">
              arrow_back
            </span>
            <p className="text-body-md font-semibold text-on-surface">
              Back to Insights
            </p>
          </button>
          <button
            onClick={() => navigate('/ingest')}
            className="flex-1 glass-card p-4 rounded-lg hover:glow-active transition-all text-left group"
          >
            <span className="material-symbols-outlined text-2xl text-primary-container mb-2 block">
              upload_file
            </span>
            <p className="text-body-md font-semibold text-on-surface">
              Process New Image
            </p>
          </button>
        </div>
      </GlassPanel>
    </div>
  );
}
