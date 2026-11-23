import React from 'react';

export interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: 'primary' | 'secondary' | 'outline' | 'danger' | 'ghost';
  size?: 'sm' | 'md' | 'lg';
  fullWidth?: boolean;
  isLoading?: boolean;
}

/**
 * Natively Standard Action Button
 * STRICT BRAND RULE:
 * - Text-first labels only.
 * - Never place leading decorative icons before button text.
 * - Nothing Technology-inspired: clean geometry, sharp 1px borders, generous touch targets.
 */
export const Button: React.FC<ButtonProps> = ({
  children,
  variant = 'primary',
  size = 'md',
  fullWidth = false,
  isLoading = false,
  disabled,
  className = '',
  ...props
}) => {
  const baseStyles =
    'inline-flex items-center justify-center font-mono uppercase tracking-wider text-xs font-semibold transition-all duration-150 focus:outline-none focus:ring-1 focus:ring-primaryRed disabled:opacity-40 disabled:cursor-not-allowed select-none border';

  const sizeStyles = {
    sm: 'px-3 py-1.5 text-[11px]',
    md: 'px-5 py-2.5 text-xs',
    lg: 'px-7 py-3 text-sm tracking-widest',
  };

  const variantStyles = {
    primary:
      'bg-primaryRed text-cream border-primaryRed hover:bg-burgundy hover:border-burgundy active:translate-y-[1px]',
    secondary:
      'bg-navy text-cream border-navy hover:bg-navy-dark hover:border-navy-dark active:translate-y-[1px]',
    outline:
      'bg-transparent text-navy border-navy hover:bg-navy hover:text-cream active:translate-y-[1px]',
    danger:
      'bg-transparent text-primaryRed border-primaryRed hover:bg-primaryRed hover:text-cream active:translate-y-[1px]',
    ghost:
      'bg-transparent text-navy border-transparent hover:bg-navy/10 active:translate-y-[1px]',
  };

  const widthStyle = fullWidth ? 'w-full' : '';

  return (
    <button
      className={`${baseStyles} ${sizeStyles[size]} ${variantStyles[variant]} ${widthStyle} ${className}`}
      disabled={disabled || isLoading}
      {...props}
    >
      {isLoading ? 'PROCESSING...' : children}
    </button>
  );
};
