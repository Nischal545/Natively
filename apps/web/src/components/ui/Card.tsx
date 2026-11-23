import React from 'react';

export interface CardProps extends React.HTMLAttributes<HTMLDivElement> {
  children: React.ReactNode;
  variant?: 'default' | 'inverted' | 'accent';
  className?: string;
}

export const Card: React.FC<CardProps> = ({
  children,
  variant = 'default',
  className = '',
  ...props
}) => {
  const variants = {
    default: 'bg-cream/50 text-navy border border-navy/15',
    inverted: 'bg-navy text-cream border border-cream/20',
    accent: 'bg-cream text-navy border-2 border-primaryRed',
  };

  return (
    <div className={`p-6 transition-all ${variants[variant]} ${className}`} {...props}>
      {children}
    </div>
  );
};
