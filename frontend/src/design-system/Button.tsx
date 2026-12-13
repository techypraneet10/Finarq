import React from 'react';
import { Loader2 } from 'lucide-react';

export interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: 'primary' | 'lime' | 'secondary' | 'purple' | 'emerald' | 'danger' | 'ghost' | 'outline' | 'cyan';
  size?: 'xs' | 'sm' | 'md' | 'lg';
  loading?: boolean;
  icon?: React.ReactNode;
}

export const Button: React.FC<ButtonProps> = ({
  children,
  variant = 'primary',
  size = 'md',
  loading = false,
  disabled,
  icon,
  className = '',
  ...props
}) => {
  const baseStyles =
    'inline-flex items-center justify-center font-medium rounded-lg transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-obsidian-action focus-visible:ring-offset-2 focus-visible:ring-offset-obsidian-bg disabled:opacity-50 disabled:cursor-not-allowed disabled:pointer-events-none select-none cursor-pointer';

  const variantStyles = {
    primary:
      'bg-obsidian-action hover:opacity-90 text-obsidian-action-text font-semibold border border-obsidian-action shadow-sm',
    lime:
      'bg-obsidian-elevated hover:bg-obsidian-hover text-obsidian-text border border-obsidian-border',
    purple:
      'bg-obsidian-elevated hover:bg-obsidian-hover text-obsidian-text border border-obsidian-border',
    emerald:
      'bg-obsidian-surface-2 hover:bg-obsidian-hover text-obsidian-success border border-obsidian-border',
    cyan:
      'bg-obsidian-surface-2 hover:bg-obsidian-hover text-obsidian-text-secondary border border-obsidian-border',
    secondary:
      'bg-obsidian-surface-2 hover:bg-obsidian-hover text-obsidian-text border border-obsidian-border',
    danger:
      'bg-red-600 hover:bg-red-500 text-white border border-red-600',
    outline:
      'border border-obsidian-border hover:bg-obsidian-hover text-obsidian-text-secondary hover:text-obsidian-text',
    ghost:
      'text-obsidian-muted hover:text-obsidian-text hover:bg-obsidian-hover',
  };

  const sizeStyles = {
    xs: 'text-[11px] px-2 py-1 gap-1',
    sm: 'text-xs px-2.5 py-1.5 gap-1.5',
    md: 'text-sm px-3.5 py-2 gap-2',
    lg: 'text-base px-5 py-2.5 gap-2.5',
  };

  return (
    <button
      className={`${baseStyles} ${variantStyles[variant]} ${sizeStyles[size]} ${className}`}
      disabled={disabled || loading}
      {...props}
    >
      {loading ? (
        <Loader2 className="w-4 h-4 animate-spin text-current shrink-0" />
      ) : (
        icon && <span className="inline-flex shrink-0">{icon}</span>
      )}
      {children && <span>{children}</span>}
    </button>
  );
};
