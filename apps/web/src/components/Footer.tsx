import React from 'react';
import { Link } from 'react-router-dom';

export const Footer: React.FC = () => {
  return (
    <footer className="w-full border-t border-navy/15 bg-cream py-12 mt-auto">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-8 mb-8">
          {/* Brand Column */}
          <div className="space-y-3">
            <span className="font-mono text-lg font-bold tracking-tight text-navy">
              NATIVELY<span className="text-primaryRed">.</span>
            </span>
            <p className="text-xs text-navy/70 leading-relaxed font-sans max-w-xs">
              A multilingual dictionary, translation, and language-learning ecosystem with native
              Nepali Unicode Devanagari precision.
            </p>
            <div className="flex items-center space-x-2 font-mono text-[10px] text-navy/50">
              <span className="inline-block w-2 h-2 rounded-full bg-primaryRed"></span>
              <span>ENGINE V0.4.0-BETA</span>
            </div>
          </div>

          {/* Lexical Tools */}
          <div className="space-y-2">
            <p className="font-mono text-xs uppercase tracking-wider text-navy font-semibold">
              LEXICAL TOOLS
            </p>
            <ul className="space-y-1.5 text-xs font-mono text-navy/70">
              <li>
                <Link to="/dictionary" className="hover:text-primaryRed">
                  Bilingual Dictionary
                </Link>
              </li>
              <li>
                <Link to="/translate" className="hover:text-primaryRed">
                  Sentence Translator
                </Link>
              </li>
              <li>
                <Link to="/dictionary?q=पानी" className="hover:text-primaryRed">
                  Nepali Vocabulary (पानी)
                </Link>
              </li>
              <li>
                <Link to="/dictionary?q=spring" className="hover:text-primaryRed">
                  Polysemy Lookup (spring)
                </Link>
              </li>
            </ul>
          </div>

          {/* Study & Retention */}
          <div className="space-y-2">
            <p className="font-mono text-xs uppercase tracking-wider text-navy font-semibold">
              RETENTION
            </p>
            <ul className="space-y-1.5 text-xs font-mono text-navy/70">
              <li>
                <Link to="/favorites" className="hover:text-primaryRed">
                  Saved Words
                </Link>
              </li>
              <li>
                <Link to="/collections" className="hover:text-primaryRed">
                  Vocabulary Decks
                </Link>
              </li>
              <li>
                <Link to="/history" className="hover:text-primaryRed">
                  Search Telemetry
                </Link>
              </li>
              <li>
                <Link to="/dashboard" className="hover:text-primaryRed">
                  Learner Dashboard
                </Link>
              </li>
            </ul>
          </div>

          {/* Platform & Partnership */}
          <div className="space-y-2">
            <p className="font-mono text-xs uppercase tracking-wider text-navy font-semibold">
              PARTNERSHIP
            </p>
            <ul className="space-y-1.5 text-xs font-mono text-navy/70">
              <li>
                <a href="#advertise" className="hover:text-primaryRed font-medium">
                  Advertise with Natively
                </a>
              </li>
              <li>
                <Link to="/profile" className="hover:text-primaryRed">
                  Account Management
                </Link>
              </li>
              <li>
                <Link to="/settings" className="hover:text-primaryRed">
                  Privacy & Settings
                </Link>
              </li>
            </ul>
          </div>
        </div>

        {/* Bottom Bar */}
        <div className="border-t border-navy/10 pt-6 flex flex-col sm:flex-row items-center justify-between gap-4 font-mono text-[11px] text-navy/50">
          <p>© {new Date().getFullYear()} Natively Ecosystem. All rights reserved.</p>
          <p className="tracking-widest">DESIGNED WITH MINIMALIST PRECISION</p>
        </div>
      </div>
    </footer>
  );
};
