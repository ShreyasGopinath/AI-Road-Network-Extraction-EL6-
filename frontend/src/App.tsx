import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { Toaster } from 'react-hot-toast';
import Sidebar from './components/Sidebar';
import TopBar from './components/TopBar';
import Overview from './pages/Overview';
import Ingest from './pages/Ingest';
import Segment from './pages/Segment';
import Graph from './pages/Graph';
import Insights from './pages/Insights';
import Export from './pages/Export';

function App() {
  return (
    <Router>
      <div className="flex h-screen bg-background text-on-surface overflow-hidden">
        <Sidebar />

        <div className="flex-1 flex flex-col overflow-hidden">
          <TopBar />

          <main className="flex-1 overflow-auto custom-scrollbar">
            <Routes>
              <Route path="/" element={<Navigate to="/overview" replace />} />
              <Route path="/overview" element={<Overview />} />
              <Route path="/ingest" element={<Ingest />} />
              <Route path="/segment" element={<Segment />} />
              <Route path="/graph" element={<Graph />} />
              <Route path="/insights" element={<Insights />} />
              <Route path="/export" element={<Export />} />
            </Routes>
          </main>
        </div>

        <Toaster
          position="top-right"
          toastOptions={{
            duration: 4000,
            style: {
              background: '#2a2a2c',
              color: '#e5e1e4',
              border: '1px solid rgba(255, 255, 255, 0.1)',
            },
            success: {
              iconTheme: {
                primary: '#00e5ff',
                secondary: '#131315',
              },
            },
            error: {
              iconTheme: {
                primary: '#ffb4ab',
                secondary: '#131315',
              },
            },
          }}
        />
      </div>
    </Router>
  );
}

export default App;
