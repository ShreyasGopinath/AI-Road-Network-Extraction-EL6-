import { useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { BarChart, Bar, LineChart, Line, PieChart, Pie, Cell, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import GlassPanel from '../components/GlassPanel';
import MetricCard from '../components/MetricCard';
import { useAppStore } from '../store/useAppStore';

const COLORS = ['#00e5ff', '#2979ff', '#00c853', '#ffb4ab'];

export default function Insights() {
  const navigate = useNavigate();
  const { analytics, graph } = useAppStore();

  useEffect(() => {
    if (!analytics.connectivity) {
      navigate('/graph');
    }
  }, [analytics, navigate]);

  if (!analytics.connectivity) {
    return null;
  }

  // Only compute data after confirming analytics exists
  const connectivityData = [
    { name: 'Components', value: analytics.connectivity?.num_components || 0 },
    { name: 'Largest Component', value: analytics.connectivity?.largest_component_size || 0 },
    { name: 'Avg Degree', value: Number(analytics.connectivity?.average_degree || 0).toFixed(2) },
  ];

  const densityData = [
    { name: 'Road Density', value: (analytics.density?.road_density || 0) * 100 },
    { name: 'Node Density', value: (analytics.density?.node_density || 0) * 100000 },
  ];

  const tortuosityData = [
    { name: 'Average', value: Number(analytics.tortuosity?.average_tortuosity || 0).toFixed(3) },
    { name: 'Maximum', value: Number(analytics.tortuosity?.max_tortuosity || 0).toFixed(3) },
  ];

  const pieData = [
    { name: 'Nodes', value: graph.numNodes },
    { name: 'Edges', value: graph.numEdges },
    { name: 'Branches', value: graph.skeletonStats?.numBranches || 0 },
    { name: 'Endpoints', value: graph.skeletonStats?.numEndpoints || 0 },
  ];

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <GlassPanel className="p-6">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-headline-md font-headline text-on-surface mb-1">
              Network Analytics & Insights
            </h2>
            <p className="text-body-md text-on-surface-variant">
              Comprehensive metrics and analysis of the extracted road network
            </p>
          </div>
          <button
            onClick={() => navigate('/export')}
            className="px-6 py-3 bg-primary-container text-on-primary rounded-lg font-semibold hover:bg-primary-fixed transition-colors flex items-center gap-2"
          >
            <span className="material-symbols-outlined">download</span>
            Export Results
          </button>
        </div>
      </GlassPanel>

      {/* Key Metrics */}
      <div className="grid grid-cols-4 gap-4">
        <MetricCard
          icon="device_hub"
          label="COMPONENTS"
          value={analytics.connectivity?.num_components || 0}
          color="primary"
        />
        <MetricCard
          icon="density_medium"
          label="ROAD DENSITY"
          value={((analytics.density?.road_density || 0) * 100).toFixed(2)}
          unit="%"
          color="secondary"
        />
        <MetricCard
          icon="route"
          label="AVG TORTUOSITY"
          value={(analytics.tortuosity?.average_tortuosity || 0).toFixed(3)}
          color="tertiary"
        />
        <MetricCard
          icon="hub"
          label="AVG DEGREE"
          value={(analytics.connectivity?.average_degree || 0).toFixed(2)}
          color="primary"
        />
      </div>

      {/* Charts Row 1 */}
      <div className="grid grid-cols-2 gap-6">
        {/* Connectivity Metrics */}
        <GlassPanel className="p-6">
          <h3 className="text-headline-md font-headline text-on-surface mb-4 flex items-center gap-2">
            <span className="material-symbols-outlined text-primary-container">
              device_hub
            </span>
            Connectivity Metrics
          </h3>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={connectivityData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#3b494c" />
              <XAxis dataKey="name" stroke="#bac9cc" />
              <YAxis stroke="#bac9cc" />
              <Tooltip
                contentStyle={{
                  backgroundColor: '#2a2a2c',
                  border: '1px solid rgba(255, 255, 255, 0.1)',
                  borderRadius: '8px',
                }}
              />
              <Bar dataKey="value" fill="#00e5ff" />
            </BarChart>
          </ResponsiveContainer>
        </GlassPanel>

        {/* Density Metrics */}
        <GlassPanel className="p-6">
          <h3 className="text-headline-md font-headline text-on-surface mb-4 flex items-center gap-2">
            <span className="material-symbols-outlined text-secondary-container">
              density_medium
            </span>
            Density Metrics
          </h3>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={densityData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#3b494c" />
              <XAxis dataKey="name" stroke="#bac9cc" />
              <YAxis stroke="#bac9cc" />
              <Tooltip
                contentStyle={{
                  backgroundColor: '#2a2a2c',
                  border: '1px solid rgba(255, 255, 255, 0.1)',
                  borderRadius: '8px',
                }}
              />
              <Bar dataKey="value" fill="#2979ff" />
            </BarChart>
          </ResponsiveContainer>
        </GlassPanel>
      </div>

      {/* Charts Row 2 */}
      <div className="grid grid-cols-2 gap-6">
        {/* Tortuosity Metrics */}
        <GlassPanel className="p-6">
          <h3 className="text-headline-md font-headline text-on-surface mb-4 flex items-center gap-2">
            <span className="material-symbols-outlined text-tertiary-container">
              route
            </span>
            Tortuosity Analysis
          </h3>
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={tortuosityData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#3b494c" />
              <XAxis dataKey="name" stroke="#bac9cc" />
              <YAxis stroke="#bac9cc" />
              <Tooltip
                contentStyle={{
                  backgroundColor: '#2a2a2c',
                  border: '1px solid rgba(255, 255, 255, 0.1)',
                  borderRadius: '8px',
                }}
              />
              <Line type="monotone" dataKey="value" stroke="#00c853" strokeWidth={2} />
            </LineChart>
          </ResponsiveContainer>
        </GlassPanel>

        {/* Network Composition */}
        <GlassPanel className="p-6">
          <h3 className="text-headline-md font-headline text-on-surface mb-4 flex items-center gap-2">
            <span className="material-symbols-outlined text-primary-container">
              pie_chart
            </span>
            Network Composition
          </h3>
          <ResponsiveContainer width="100%" height={300}>
            <PieChart>
              <Pie
                data={pieData}
                cx="50%"
                cy="50%"
                labelLine={false}
                label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(0)}%`}
                outerRadius={100}
                fill="#8884d8"
                dataKey="value"
              >
                {pieData.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                ))}
              </Pie>
              <Tooltip
                contentStyle={{
                  backgroundColor: '#2a2a2c',
                  border: '1px solid rgba(255, 255, 255, 0.1)',
                  borderRadius: '8px',
                }}
              />
            </PieChart>
          </ResponsiveContainer>
        </GlassPanel>
      </div>

      {/* Detailed Metrics */}
      <GlassPanel className="p-6">
        <h3 className="text-headline-md font-headline text-on-surface mb-4 flex items-center gap-2">
          <span className="material-symbols-outlined text-primary-container">
            table_chart
          </span>
          Detailed Metrics
        </h3>
        <div className="grid grid-cols-3 gap-4">
          {/* Connectivity */}
          <div className="glass-card p-4 rounded-lg">
            <h4 className="text-label-caps text-on-surface-variant mb-3">
              CONNECTIVITY
            </h4>
            <div className="space-y-2">
              <div className="flex justify-between">
                <span className="text-data-sm text-on-surface-variant">Components</span>
                <span className="text-data-sm text-on-surface font-medium">
                  {analytics.connectivity?.num_components || 0}
                </span>
              </div>
              <div className="flex justify-between">
                <span className="text-data-sm text-on-surface-variant">Largest Component</span>
                <span className="text-data-sm text-on-surface font-medium">
                  {analytics.connectivity?.largest_component_size || 0}
                </span>
              </div>
              <div className="flex justify-between">
                <span className="text-data-sm text-on-surface-variant">Average Degree</span>
                <span className="text-data-sm text-on-surface font-medium">
                  {(analytics.connectivity?.average_degree || 0).toFixed(2)}
                </span>
              </div>
            </div>
          </div>

          {/* Density */}
          <div className="glass-card p-4 rounded-lg">
            <h4 className="text-label-caps text-on-surface-variant mb-3">
              DENSITY
            </h4>
            <div className="space-y-2">
              <div className="flex justify-between">
                <span className="text-data-sm text-on-surface-variant">Road Density</span>
                <span className="text-data-sm text-on-surface font-medium">
                  {((analytics.density?.road_density || 0) * 100).toFixed(2)}%
                </span>
              </div>
              <div className="flex justify-between">
                <span className="text-data-sm text-on-surface-variant">Node Density</span>
                <span className="text-data-sm text-on-surface font-medium">
                  {((analytics.density?.node_density || 0) * 100000).toFixed(2)}
                </span>
              </div>
            </div>
          </div>

          {/* Tortuosity */}
          <div className="glass-card p-4 rounded-lg">
            <h4 className="text-label-caps text-on-surface-variant mb-3">
              TORTUOSITY
            </h4>
            <div className="space-y-2">
              <div className="flex justify-between">
                <span className="text-data-sm text-on-surface-variant">Average</span>
                <span className="text-data-sm text-on-surface font-medium">
                  {(analytics.tortuosity?.average_tortuosity || 0).toFixed(3)}
                </span>
              </div>
              <div className="flex justify-between">
                <span className="text-data-sm text-on-surface-variant">Maximum</span>
                <span className="text-data-sm text-on-surface font-medium">
                  {(analytics.tortuosity?.max_tortuosity || 0).toFixed(3)}
                </span>
              </div>
            </div>
          </div>
        </div>
      </GlassPanel>
    </div>
  );
}
