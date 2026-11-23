import React from 'react';

export interface BadgeProps {
  children: React.ReactNode;
  variant?: 'default' | 'verified' | 'ai' | 'pos' | 'danger';
  className?: string;
}

export const Badge: React.FC<BadgeProps> = ({
  children,
  variant = 'default',
  className = '',
}) => {
  const base =
    'inline-flex items-center px-2 py-0.5 text-[10px] font-mono uppercase tracking-wider font-medium border';

  const variants = {
    default: 'bg-navy/5 text-navy border-navy/20',
    verified: 'bg-navy text-cream border-navy',
    ai: 'bg-mutedBlue/20 text-navy border-mutedBlue/50',
    pos: 'bg-cream text-burgundy border-burgundy/30',
    danger: 'bg-primaryRed/10 text-primaryRed border-primaryRed/30',
  };

  return <span className={`${base} ${variants[variant]} ${className}`}>{children}</span>;
};
