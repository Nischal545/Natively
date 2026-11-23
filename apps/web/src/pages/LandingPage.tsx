import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Button } from '../components/ui/Button';
import { Card } from '../components/ui/Card';
import { Badge } from '../components/ui/Badge';
import { AdvertiseSection } from '../components/AdvertiseSection';

export const LandingPage: React.FC = () => {
  const [searchQuery, setSearchQuery] = useState('');
  const navigate = useNavigate();

  const handleSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (searchQuery.trim()) {
      navigate(`/dictionary?q=${encodeURIComponent(searchQuery.trim())}`);
    }
  };

  const sampleQueries = ['पानी', 'spring', 'घर', 'ख्याल राख्नु', 'namaste'];

  return (
    <div className="w-full">
      {/* Hero Section */}
      <section className="py-16 sm:py-24 border-b border-navy/15">
        <div className="max-w-4xl mx-auto px-4 text-center">
          <div className="inline-flex items-center space-x-2 font-mono text-xs uppercase tracking-widest text-primaryRed mb-4 border border-primaryRed/30 px-2.5 py-1">
            <span>NEPALI // ENGLISH // GLOBAL</span>
          </div>

          <h1 className="text-4xl sm:text-6xl font-black text-navy tracking-tight leading-tight mb-6 font-sans">
            WORDS WITH CONTEXT<span className="text-primaryRed">.</span>
            <br />
            TRANSLATION WITHOUT COMPROMISE<span className="text-primaryRed">.</span>
          </h1>

          <p className="text-base sm:text-lg text-navy/75 max-w-2xl mx-auto mb-10 leading-relaxed">
            The next-generation multilingual dictionary and translation ecosystem. Built with native
            Devanagari script clearance, meaning-level polysemy disambiguation, and automated lexical synthesis.
          </p>

          {/* Instant Search Bar */}
          <form
            onSubmit={handleSearchSubmit}
            className="max-w-2xl mx-auto flex flex-col sm:flex-row items-stretch gap-2 mb-6"
          >
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Search a word, phrase (e.g. पानी, spring, ख्याल राख्नु)..."
              className="flex-1 bg-cream border-2 border-navy px-4 py-3 text-base text-navy font-devanagari placeholder:text-navy/40 focus:outline-none focus:border-primaryRed focus:ring-1 focus:ring-primaryRed"
            />
            <Button variant="primary" size="lg" type="submit">
              SEARCH DICTIONARY
            </Button>
          </form>

          {/* Quick suggestions pills */}
          <div className="flex flex-wrap items-center justify-center gap-2 font-mono text-xs text-navy/60">
            <span>POPULAR TERMS:</span>
            {sampleQueries.map((term) => (
              <button
                key={term}
                onClick={() => navigate(`/dictionary?q=${encodeURIComponent(term)}`)}
                className="px-2 py-0.5 border border-navy/20 hover:border-primaryRed hover:text-primaryRed transition-colors font-devanagari"
              >
                {term}
              </button>
            ))}
          </div>
        </div>
      </section>

      {/* Product Highlights Grid */}
      <section className="py-16 border-b border-navy/15 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="mb-10 text-left">
          <p className="font-mono text-xs uppercase tracking-widest text-primaryRed font-semibold mb-1">
            CORE ARCHITECTURE
          </p>
          <h2 className="text-2xl sm:text-3xl font-bold text-navy tracking-tight">
            Designed for Linguistic Depth
          </h2>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <Card variant="default">
            <Badge variant="pos" className="mb-3">
              POLYSEMY ENGINE
            </Badge>
            <h3 className="text-lg font-bold text-navy mb-2 font-sans">
              Sense-Level Translations
            </h3>
            <p className="text-xs text-navy/75 leading-relaxed">
              Words like English <em>spring</em> link independently to discrete meanings: water source
              (मुहान), vernal season (वसन्त), and mechanical coil (कमानी). Zero translation collisions.
            </p>
          </Card>

          <Card variant="default">
            <Badge variant="ai" className="mb-3">
              AUTOMATED PIPELINE
            </Badge>
            <h3 className="text-lg font-bold text-navy mb-2 font-sans">
              AI Lexical Synthesis
            </h3>
            <p className="text-xs text-navy/75 leading-relaxed">
              Missing terms are dynamically ingested and enriched with NFC normalization, grammatical
              conjugation, IPA phonetics, and clear confidence scores.
            </p>
          </Card>

          <Card variant="default">
            <Badge variant="verified" className="mb-3">
              RETENTION ENGINE
            </Badge>
            <h3 className="text-lg font-bold text-navy mb-2 font-sans">
              SuperMemo SM-2 Spaced Repetition
            </h3>
            <p className="text-xs text-navy/75 leading-relaxed">
              Save words directly to customized vocabulary decks. Adaptive review intervals ensure
              vocabulary transitions from working memory to permanent fluency.
            </p>
          </Card>
        </div>
      </section>

      {/* User-facing Advertise with Natively Section */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <AdvertiseSection />
      </div>
    </div>
  );
};
