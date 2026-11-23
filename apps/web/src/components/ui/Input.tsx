import React from 'react';

export interface InputProps extends React.InputHTMLAttributes<HTMLInputElement> {
  label?: string;
  error?: string;
  hint?: string;
}

export const Input = React.forwardRef<HTMLInputElement, InputProps>(
  ({ label, error, hint, className = '', id, ...props }, ref) => {
    const inputId = id || (label ? label.toLowerCase().replace(/\s+/g, '-') : undefined);

    return (
      <div className="w-full text-left">
        {label && (
          <label
            htmlFor={inputId}
            className="block text-[11px] font-mono uppercase tracking-wider text-navy/70 mb-1.5 font-medium"
          >
            {label}
          </label>
        )}
        <input
          id={inputId}
          ref={ref}
          className={`w-full bg-cream border border-navy/30 text-navy px-3.5 py-2.5 text-sm transition-colors placeholder:text-navy/40 focus:outline-none focus:border-navy focus:ring-1 focus:ring-navy ${
            error ? 'border-primaryRed focus:border-primaryRed focus:ring-primaryRed' : ''
          } ${className}`}
          {...props}
        />
        {hint && !error && (
          <p className="mt-1 text-[11px] text-navy/60 font-mono">{hint}</p>
        )}
        {error && (
          <p className="mt-1 text-[11px] text-primaryRed font-mono font-medium">{error}</p>
        )}
      </div>
    );
  }
);

Input.displayName = 'Input';
