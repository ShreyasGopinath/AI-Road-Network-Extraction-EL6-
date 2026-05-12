import { NavLink } from 'react-router-dom';

interface NavItem {
  path: string;
  icon: string;
  label: string;
}

const navItems: NavItem[] = [
  { path: '/overview', icon: 'dashboard', label: 'Overview' },
  { path: '/ingest', icon: 'upload_file', label: 'Ingest' },
  { path: '/segment', icon: 'polyline', label: 'Segment' },
  { path: '/graph', icon: 'account_tree', label: 'Graph' },
  { path: '/insights', icon: 'analytics', label: 'Insights' },
  { path: '/export', icon: 'download', label: 'Export' },
];

export default function Sidebar() {
  return (
    <aside className="w-panel-sidebar bg-surface/90 backdrop-blur-2xl flex flex-col h-full py-6 border-r border-white/10 shadow-none z-10">
      {/* Logo */}
      <div className="px-6 mb-8">
        <div className="flex items-center gap-3 mb-6">
          <div className="w-10 h-10 rounded bg-surface-container-high flex items-center justify-center border border-white/10">
            <span className="material-symbols-outlined text-primary">radar</span>
          </div>
          <div>
            <div className="font-headline-md text-[16px] leading-[24px] font-bold text-on-surface">Project Phoenix</div>
            <div className="font-label-caps text-label-caps text-on-surface-variant">V4-Beta Inference</div>
          </div>
        </div>
      </div>

      {/* Navigation */}
      <nav className="flex-1 px-4 space-y-1">
        {navItems.map((item) => (
          <NavLink
            key={item.path}
            to={item.path}
            className={({ isActive }) =>
              `flex items-center gap-3 px-4 py-3 rounded-lg transition-all duration-200 group ${
                isActive
                  ? 'text-primary bg-primary/10 border-r-2 border-primary-container shadow-[0_0_15px_rgba(0,229,255,0.2)]'
                  : 'text-on-surface-variant hover:bg-surface-container-high hover:text-primary'
              }`
            }
          >
            {({ isActive }) => (
              <>
                <span className="material-symbols-outlined group-hover:translate-x-1 duration-200">
                  {item.icon}
                </span>
                <span className="font-label-caps text-label-caps">{item.label}</span>
              </>
            )}
          </NavLink>
        ))}
      </nav>

      {/* Footer */}
      <div className="px-4 mt-auto space-y-1 pt-6 border-t border-white/10">
        <a className="flex items-center gap-3 px-4 py-3 rounded-lg text-on-surface-variant hover:bg-surface-container-high hover:text-primary transition-all group" href="#">
          <span className="material-symbols-outlined group-hover:translate-x-1 duration-200">terminal</span>
          <span className="font-label-caps text-label-caps">Logs</span>
        </a>
        <a className="flex items-center gap-3 px-4 py-3 rounded-lg text-on-surface-variant hover:bg-surface-container-high hover:text-primary transition-all group" href="#">
          <span className="material-symbols-outlined group-hover:translate-x-1 duration-200">help_center</span>
          <span className="font-label-caps text-label-caps">Support</span>
        </a>
      </div>
    </aside>
  );
}
