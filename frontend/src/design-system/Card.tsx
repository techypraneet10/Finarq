import React from 'react';

export interface CardProps extends React.HTMLAttributes<HTMLDivElement> {
  variant?: 'glass' | 'solid' | 'subtle' | 'metallic';
  children: React.ReactNode;
  header?: React.ReactNode;
  footer?: React.ReactNode;
  title?: string;
  subtitle?: string;
  badge?: React.ReactNode;
  actions?: React.ReactNode;
}

export const Card: React.FC<CardProps> = ({
  variant = 'solid',
  children,
  header,
  footer,
  title,
  subtitle,
  badge,
  actions,
  className = '',
  ...props
}) => {
  const variantStyles = {
    glass: 'bg-obsidian-surface border border-obsidian-border-subtle rounded-xl',
    metallic: 'bg-obsidian-surface-2 border border-obsidian-border rounded-xl',
    solid: 'bg-obsidian-surface border border-obsidian-border-subtle rounded-xl',
    subtle: 'bg-obsidian-surface-2/60 border border-obsidian-border-subtle rounded-xl',
  };

  return (
    <div className={`${variantStyles[variant]} overflow-hidden ${className}`} {...props}>
      {(header || title || subtitle || actions || badge) && (
        <div className="px-4 py-3 border-b border-obsidian-border-subtle flex items-center justify-between gap-3">
          {header ? (
            header
          ) : (
            <div className="flex flex-col min-w-0">
              <div className="flex items-center gap-2">
                {title && <h3 className="text-sm font-semibold text-obsidian-text truncate">{title}</h3>}
                {badge}
              </div>
              {subtitle && <p className="text-[11px] text-obsidian-muted truncate mt-0.5">{subtitle}</p>}
            </div>
          )}
          {actions && <div className="flex items-center gap-2 shrink-0">{actions}</div>}
        </div>
      )}
      <div className="p-4">{children}</div>
      {footer && <div className="px-4 py-3 bg-obsidian-surface-2/50 border-t border-obsidian-border-subtle">{footer}</div>}
    </div>
  );
};
