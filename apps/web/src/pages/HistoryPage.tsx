import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { fetchSearchHistory, clearSearchHistory, SearchHistoryItem } from '../api/dictionary';
import { Card } from '../components/ui/Card';
import { Button } from '../components/ui/Button';

export const HistoryPage: React.FC = () => {
  const [history, setHistory] = useState<SearchHistoryItem[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [clearing, setClearing] = useState(false);
  const navigate = useNavigate();

  const loadHistory = () => {
    setIsLoading(true);
    fetchSearchHistory()
      .then((data) => setHistory(data))
      .finally(() => setIsLoading(false));
  };

  useEffect(() => {
    loadHistory();
  }, []);

  const handleClear = async () => {
    if (!confirm('Are you sure you want to clear your entire search history?')) return;
    setClearing(true);
    try {
      await clearSearchHistory();
      setHistory([]);
    } catch {
      alert('Failed to clear search history.');
    } finally {
      setClearing(false);
    }
  };

  return (
    <div className="max-w-4xl mx-auto px-4 py-8">
      <div className="border-b border-navy/15 pb-4 mb-6 flex items-center justify-between">
        <div>
          <span className="font-mono text-xs uppercase tracking-widest text-primaryRed font-bold">
            USER TELEMETRY // SEARCH LOGS
          </span>
          <h1 className="text-3xl font-extrabold text-navy tracking-tight mt-1">
            Search History ({history.length})
          </h1>
        </div>
        {history.length > 0 && (
          <Button variant="danger" size="sm" onClick={handleClear} isLoading={clearing}>
            CLEAR HISTORY
          </Button>
        )}
      </div>

      {isLoading && (
        <p className="font-mono text-xs uppercase tracking-widest text-navy/50 py-12 text-center animate-pulse">
          LOADING SEARCH HISTORY...
        </p>
      )}

      {!isLoading && history.length === 0 && (
        <Card variant="default" className="text-center py-12 border-dashed">
          <p className="text-xs font-mono text-navy/60 mb-3">No search history recorded yet.</p>
          <Button variant="primary" size="sm" onClick={() => navigate('/dictionary')}>
            EXPLORE DICTIONARY
          </Button>
        </Card>
      )}

      {history.length > 0 && (
        <Card variant="default" className="border border-navy/20 divide-y divide-navy/10 p-0">
          {history.map((h) => (
            <div
              key={h.id}
              onClick={() => navigate(`/dictionary?q=${encodeURIComponent(h.query_text)}`)}
              className="p-4 flex items-center justify-between hover:bg-navy/5 cursor-pointer transition-colors"
            >
              <div>
                <p className="font-devanagari text-base font-semibold text-navy">
                  {h.query_text}
                </p>
                <div className="flex items-center space-x-2 font-mono text-[10px] text-navy/50 mt-0.5">
                  <span>LANG: {h.language ? h.language.toUpperCase() : 'AUTO'}</span>
                  <span>•</span>
                  <span>{h.result_count} RESULTS</span>
                </div>
              </div>
              <span className="font-mono text-[11px] text-navy/40">
                {new Date(h.searched_at).toLocaleString()}
              </span>
            </div>
          ))}
        </Card>
      )}
    </div>
  );
};
