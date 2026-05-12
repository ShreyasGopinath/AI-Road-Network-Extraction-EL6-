import { useLocation } from 'react-router-dom';

const pageTitles: Record<string, string> = {
  '/overview': 'System Overview',
  '/ingest': 'Data Ingestion',
  '/segment': 'Road Segmentation',
  '/graph': 'Network Graph',
  '/insights': 'Analytics & Insights',
  '/export': 'Export Results',
};

export default function TopBar() {
  const location = useLocation();
  const pageTitle = pageTitles[location.pathname] || 'GeoRoad AI';

  return (
    <header className="bg-surface/80 backdrop-blur-xl flex justify-between items-center w-full px-margin-desktop h-16 border-b border-white/10 shadow-none">
      <div className="font-headline-md text-headline-md font-bold tracking-tighter text-primary">
        GEO-ROAD AI
      </div>

      <div className="flex items-center gap-4">
        <div className="flex gap-2 text-on-surface-variant">
          <button className="w-10 h-10 flex items-center justify-center rounded-full hover:bg-primary/10 hover:text-primary-fixed-dim transition-colors active:scale-95 duration-150">
            <span className="material-symbols-outlined">memory</span>
          </button>
          <button className="w-10 h-10 flex items-center justify-center rounded-full hover:bg-primary/10 hover:text-primary-fixed-dim transition-colors active:scale-95 duration-150">
            <span className="material-symbols-outlined">notifications</span>
          </button>
          <button className="w-10 h-10 flex items-center justify-center rounded-full hover:bg-primary/10 hover:text-primary-fixed-dim transition-colors active:scale-95 duration-150">
            <span className="material-symbols-outlined">settings</span>
          </button>
        </div>

        <button className="bg-primary text-on-primary px-4 py-2 rounded font-headline-md text-[14px] leading-[20px] font-semibold hover:bg-primary-container transition-colors active:scale-95 duration-150">
          Run Inference
        </button>
      </div>
    </header>
  );
}
