import { ReactNode } from 'react';
import clsx from 'clsx';

interface GlassPanelProps {
  children: ReactNode;
  className?: string;
  variant?: 'panel' | 'card';
}

export default function GlassPanel({
  children,
  className,
  variant = 'panel'
}: GlassPanelProps) {
  return (
    <div
      className={clsx(
        'rounded-xl',
        variant === 'panel' ? 'glass-panel' : 'glass-card',
        className
      )}
    >
      {children}
    </div>
  );
}
