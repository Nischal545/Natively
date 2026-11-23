import React, { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { fetchLearningStats, LearningStats } from '../api/learning';
import { fetchSearchHistory, SearchHistoryItem } from '../api/dictionary';
import { Card } from '../components/ui/Card';
import { Button } from '../components/ui/Button';

export const DashboardPage: React.FC = () => {
  const { user } = useAuth();
  const navigate = useNavigate();

  const [stats, setStats] = useState<LearningStats | null>(null);
  const [history, setHistory] = useState<SearchHistoryItem[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [searchVal, setSearchVal] = useState('');

  useEffect(() => {
    Promise.all([fetchLearningStats().catch(() => null), fetchSearchHistory().catch(() => [])])
      .then(([statsData, historyData]) => {
        setStats(statsData);
        setHistory(historyData);
      })
      .finally(() => setIsLoading(false));
  }, []);

  const handleQuickSearch = (e: React.FormEvent) => {
    e.preventDefault();
    if (searchVal.trim()) {
      navigate(`/dictionary?q=${encodeURIComponent(searchVal.trim())}`);
    }
  };

  return (
    <div className="max-w-6xl mx-auto px-4 py-8 space-y-8">
      {/* Welcome Banner */}
      <div className="border-b border-navy/15 pb-6 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <span className="font-mono text-xs uppercase tracking-widest text-primaryRed font-bold">
            LEARNER PORTAL // ACTIVE SESSION
          </span>
          <h1 className="text-3xl font-black text-navy mt-1">
            Welcome, {user?.username}
          </h1>
          <p className="text-xs text-navy/60 font-mono mt-1">
            Account: {user?.email} • Native: {user?.native_language?.name || 'Nepali'}
          </p>
        </div>

        <div className="flex flex-wrap gap-2">
          <Button variant="primary" size="sm" onClick={() => navigate('/dictionary')}>
            DICTIONARY SEARCH
          </Button>
          <Button variant="outline" size="sm" onClick={() => navigate('/translate')}>
            TRANSLATE
          </Button>
        </div>
      </div>

      {/* Quick Search */}
      <Card variant="default" className="border-2 border-navy p-6">
        <h2 className="font-mono text-xs uppercase tracking-wider text-navy/70 mb-3 font-semibold">
          QUICK LEXICAL LOOKUP
        </h2>
        <form onSubmit={handleQuickSearch} className="flex gap-2">
          <input
            type="text"
            value={searchVal}
            onChange={(e) => setSearchVal(e.target.value)}
            placeholder="Search word or phrase (e.g. पानी, spring, घर)..."
            className="flex-1 bg-cream border border-navy px-4 py-2.5 text-sm font-devanagari focus:outline-none focus:border-primaryRed"
          />
          <Button variant="secondary" size="md" type="submit">
            LOOKUP
          </Button>
        </form>
      </Card>

      {/* Spaced Repetition Stats Grid */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <Card variant="default">
          <p className="font-mono text-[10px] uppercase text-navy/60">SAVED WORDS</p>
          <p className="text-3xl font-black text-navy mt-1">
            {isLoading ? '...' : stats?.total_saved_words ?? 0}
          </p>
          <Link
            to="/favorites"
            className="inline-block mt-2 font-mono text-[11px] text-primaryRed font-semibold hover:underline"
          >
            VIEW SAVED ➔
          </Link>
        </Card>

        <Card variant="default">
          <p className="font-mono text-[10px] uppercase text-navy/60">VOCABULARY DECKS</p>
          <p className="text-3xl font-black text-navy mt-1">
            {isLoading ? '...' : stats?.total_collections ?? 0}
          </p>
          <Link
            to="/collections"
            className="inline-block mt-2 font-mono text-[11px] text-primaryRed font-semibold hover:underline"
          >
            VIEW DECKS ➔
          </Link>
        </Card>

        <Card variant="default">
          <p className="font-mono text-[10px] uppercase text-navy/60">REVIEWS DUE TODAY</p>
          <p className="text-3xl font-black text-primaryRed mt-1">
            {isLoading ? '...' : stats?.cards_due_today ?? 0}
          </p>
          <span className="inline-block mt-2 font-mono text-[11px] text-navy/50">
            SUPERMEMO SM-2
          </span>
        </Card>

        <Card variant="default">
          <p className="font-mono text-[10px] uppercase text-navy/60">TOTAL REVIEWS</p>
          <p className="text-3xl font-black text-navy mt-1">
            {isLoading ? '...' : stats?.total_reviews_done ?? 0}
          </p>
          <span className="inline-block mt-2 font-mono text-[11px] text-navy/50">
            LIFETIME PRACTICE
          </span>
        </Card>
      </div>

      {/* Recent Searches */}
      <Card variant="default">
        <div className="flex items-center justify-between mb-4 border-b border-navy/10 pb-3">
          <h3 className="font-mono text-xs uppercase tracking-wider text-navy font-bold">
            RECENT SEARCH TELEMETRY
          </h3>
          <Link
            to="/history"
            className="font-mono text-xs text-primaryRed hover:underline font-semibold"
          >
            ALL HISTORY ➔
          </Link>
        </div>

        {history.length === 0 ? (
          <p className="text-xs font-mono text-navy/50 py-4">No recent searches recorded yet.</p>
        ) : (
          <div className="divide-y divide-navy/10">
            {history.slice(0, 5).map((h) => (
              <div key={h.id} className="py-2.5 flex items-center justify-between">
                <button
                  onClick={() => navigate(`/dictionary?q=${encodeURIComponent(h.query_text)}`)}
                  className="font-devanagari text-sm font-semibold text-navy hover:text-primaryRed text-left"
                >
                  {h.query_text}
                </button>
                <span className="font-mono text-[10px] text-navy/50">
                  {new Date(h.searched_at).toLocaleDateString()}
                </span>
              </div>
            ))}
          </div>
        )}
      </Card>
    </div>
  );
};
