import React from 'react';

export interface BadgeProps {
  variant?: 'lime' | 'emerald' | 'amber' | 'rose' | 'purple' | 'cyan' | 'slate' | 'outline';
  size?: 'xs' | 'sm' | 'md';
  children: React.ReactNode;
  className?: string;
  icon?: React.ReactNode;
}

export const Badge: React.FC<BadgeProps> = ({
  variant = 'slate',
  size = 'sm',
  children,
  className = '',
  icon,
}) => {
  const variantStyles = {
    lime: 'bg-obsidian-elevated text-obsidian-text border border-obsidian-border',
    emerald: 'bg-obsidian-surface-2 text-obsidian-success border border-obsidian-border',
    amber: 'bg-obsidian-surface-2 text-obsidian-warning border border-obsidian-border',
    rose: 'bg-obsidian-surface-2 text-obsidian-error border border-obsidian-border',
    purple: 'bg-obsidian-elevated text-obsidian-text-secondary border border-obsidian-border',
    cyan: 'bg-obsidian-surface-2 text-obsidian-text-secondary border border-obsidian-border',
    slate: 'bg-obsidian-surface-2 text-obsidian-text-secondary border border-obsidian-border-subtle',
    outline: 'bg-transparent text-obsidian-text-secondary border border-obsidian-border',
  };

  const sizeStyles = {
    xs: 'text-[10px] px-1.5 py-0.5 rounded gap-1 font-semibold tracking-wider uppercase',
    sm: 'text-xs px-2 py-0.5 rounded-md gap-1.5 font-medium',
    md: 'text-sm px-2.5 py-1 rounded-md gap-2 font-medium',
  };

  return (
    <span
      className={`inline-flex items-center select-none font-mono-num ${variantStyles[variant]} ${sizeStyles[size]} ${className}`}
    >
      {icon && <span className="inline-flex shrink-0">{icon}</span>}
      <span>{children}</span>
    </span>
  );
};
