import React, { useState } from 'react';
import { Link, useNavigate, useLocation } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { Button } from './ui/Button';

export const Navbar: React.FC = () => {
  const { isAuthenticated, user, logout } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  const isActive = (path: string) => location.pathname === path;

  const handleLogout = () => {
    logout();
    navigate('/');
  };

  const navLinks = [
    { label: 'DICTIONARY', path: '/dictionary' },
    { label: 'TRANSLATE', path: '/translate' },
    { label: 'FAVORITES', path: '/favorites', authRequired: true },
    { label: 'COLLECTIONS', path: '/collections', authRequired: true },
    { label: 'DASHBOARD', path: '/dashboard', authRequired: true },
    { label: 'ADVERTISE', path: '/#advertise' },
  ];

  return (
    <header className="sticky top-0 z-40 w-full bg-cream/95 backdrop-blur-sm border-b border-navy/15">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
        {/* Brand Logo */}
        <Link to="/" className="flex items-center space-x-2 group">
          <span className="font-mono text-xl sm:text-2xl font-black tracking-tighter text-navy group-hover:text-primaryRed transition-colors">
            NATIVELY<span className="text-primaryRed font-bold">.</span>
          </span>
          <span className="hidden sm:inline-block font-mono text-[9px] uppercase tracking-widest text-navy/50 border border-navy/20 px-1.5 py-0.5">
            BILINGUAL // DEV
          </span>
        </Link>

        {/* Desktop Navigation Links */}
        <nav className="hidden md:flex items-center space-x-6">
          {navLinks
            .filter((link) => !link.authRequired || isAuthenticated)
            .map((link) => (
              <Link
                key={link.label}
                to={link.path}
                className={`font-mono text-xs uppercase tracking-wider transition-colors ${
                  isActive(link.path)
                    ? 'text-primaryRed font-bold border-b-2 border-primaryRed pb-0.5'
                    : 'text-navy/70 hover:text-navy font-medium'
                }`}
              >
                {link.label}
              </Link>
            ))}
        </nav>

        {/* Auth Actions (Strict text-first buttons) */}
        <div className="hidden md:flex items-center space-x-3">
          {isAuthenticated ? (
            <div className="flex items-center space-x-3">
              <Link
                to="/profile"
                className="font-mono text-xs text-navy font-semibold hover:text-primaryRed px-2 py-1"
              >
                {user?.username.toUpperCase()}
              </Link>
              <Button variant="outline" size="sm" onClick={handleLogout}>
                LOGOUT
              </Button>
            </div>
          ) : (
            <>
              <Button variant="ghost" size="sm" onClick={() => navigate('/login')}>
                SIGN IN
              </Button>
              <Button variant="primary" size="sm" onClick={() => navigate('/register')}>
                REGISTER
              </Button>
            </>
          )}
        </div>

        {/* Mobile menu toggle */}
        <div className="md:hidden flex items-center">
          <button
            onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
            className="font-mono text-xs uppercase tracking-wider px-3 py-1.5 border border-navy/20 text-navy"
            aria-label="Toggle Navigation Menu"
          >
            {mobileMenuOpen ? 'CLOSE' : 'MENU'}
          </button>
        </div>
      </div>

      {/* Mobile Drawer */}
      {mobileMenuOpen && (
        <div className="md:hidden border-b border-navy/20 bg-cream p-4 space-y-3">
          {navLinks
            .filter((link) => !link.authRequired || isAuthenticated)
            .map((link) => (
              <Link
                key={link.label}
                to={link.path}
                onClick={() => setMobileMenuOpen(false)}
                className="block font-mono text-xs uppercase tracking-wider py-1.5 text-navy hover:text-primaryRed"
              >
                {link.label}
              </Link>
            ))}
          <div className="pt-3 border-t border-navy/10 flex flex-col gap-2">
            {isAuthenticated ? (
              <>
                <Link
                  to="/profile"
                  onClick={() => setMobileMenuOpen(false)}
                  className="font-mono text-xs uppercase text-navy py-1"
                >
                  ACCOUNT // {user?.username}
                </Link>
                <Button variant="outline" size="sm" fullWidth onClick={handleLogout}>
                  LOGOUT
                </Button>
              </>
            ) : (
              <>
                <Button
                  variant="outline"
                  size="sm"
                  fullWidth
                  onClick={() => {
                    setMobileMenuOpen(false);
                    navigate('/login');
                  }}
                >
                  SIGN IN
                </Button>
                <Button
                  variant="primary"
                  size="sm"
                  fullWidth
                  onClick={() => {
                    setMobileMenuOpen(false);
                    navigate('/register');
                  }}
                >
                  REGISTER
                </Button>
              </>
            )}
          </div>
        </div>
      )}
    </header>
  );
};
