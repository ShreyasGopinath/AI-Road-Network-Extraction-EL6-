import clsx from 'clsx';

interface MetricCardProps {
  icon: string;
  label: string;
  value: string | number;
  unit?: string;
  trend?: 'up' | 'down' | 'neutral';
  trendValue?: string;
  color?: 'primary' | 'secondary' | 'tertiary';
  className?: string;
}

export default function MetricCard({
  icon,
  label,
  value,
  unit,
  trend,
  trendValue,
  color = 'primary',
  className,
}: MetricCardProps) {
  const colorClasses = {
    primary: 'text-primary-container',
    secondary: 'text-secondary-container',
    tertiary: 'text-tertiary-container',
  };

  const trendIcons = {
    up: 'trending_up',
    down: 'trending_down',
    neutral: 'trending_flat',
  };

  return (
    <div className={clsx('glass-card p-6 rounded-xl', className)}>
      <div className="flex items-start justify-between mb-4">
        <div className="flex items-center gap-3">
          <span className={clsx('material-symbols-outlined text-2xl', colorClasses[color])}>
            {icon}
          </span>
          <span className="text-label-caps text-on-surface-variant">
            {label}
          </span>
        </div>
        {trend && trendValue && (
          <div className="flex items-center gap-1">
            <span className={clsx(
              'material-symbols-outlined text-sm',
              trend === 'up' ? 'text-tertiary-container' :
              trend === 'down' ? 'text-error' :
              'text-on-surface-variant'
            )}>
              {trendIcons[trend]}
            </span>
            <span className="text-data-sm text-on-surface-variant">
              {trendValue}
            </span>
          </div>
        )}
      </div>

      <div className="flex items-baseline gap-2">
        <span className="text-display-lg font-headline text-on-surface">
          {value}
        </span>
        {unit && (
          <span className="text-body-md text-on-surface-variant">
            {unit}
          </span>
        )}
      </div>
    </div>
  );
}
