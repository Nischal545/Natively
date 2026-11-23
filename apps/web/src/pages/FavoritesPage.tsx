import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { fetchFavorites, toggleFavoriteWord, CollectionItem } from '../api/learning';
import { Card } from '../components/ui/Card';
import { Button } from '../components/ui/Button';
import { Badge } from '../components/ui/Badge';

export const FavoritesPage: React.FC = () => {
  const [items, setItems] = useState<CollectionItem[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const navigate = useNavigate();

  const loadFavorites = () => {
    setIsLoading(true);
    fetchFavorites()
      .then((data) => setItems(data))
      .catch((err) => setError(err.message || 'Failed to load saved vocabulary.'))
      .finally(() => setIsLoading(false));
  };

  useEffect(() => {
    loadFavorites();
  }, []);

  const handleRemove = async (entryId: string) => {
    try {
      await toggleFavoriteWord(entryId);
      setItems((prev) => prev.filter((i) => i.lexical_entry.id !== entryId));
    } catch {
      alert('Unable to remove item.');
    }
  };

  return (
    <div className="max-w-5xl mx-auto px-4 py-8">
      <div className="border-b border-navy/15 pb-4 mb-6 flex items-center justify-between">
        <div>
          <span className="font-mono text-xs uppercase tracking-widest text-primaryRed font-bold">
            STUDY VAULT // FAVORITES
          </span>
          <h1 className="text-3xl font-extrabold text-navy tracking-tight mt-1">
            Saved Words ({items.length})
          </h1>
        </div>
        <Button variant="outline" size="sm" onClick={() => navigate('/dictionary')}>
          SEARCH MORE WORDS
        </Button>
      </div>

      {isLoading && (
        <p className="font-mono text-xs uppercase tracking-widest text-navy/50 py-12 text-center animate-pulse">
          LOADING SAVED LEXICAL ENTRIES...
        </p>
      )}

      {error && !isLoading && (
        <Card variant="accent" className="my-4">
          <p className="text-xs font-mono text-primaryRed">{error}</p>
        </Card>
      )}

      {!isLoading && items.length === 0 && (
        <Card variant="default" className="text-center py-12 border-dashed">
          <p className="font-mono text-sm text-navy/60 mb-3">
            No saved words found in your collection.
          </p>
          <Button variant="primary" size="md" onClick={() => navigate('/dictionary')}>
            EXPLORE DICTIONARY
          </Button>
        </Card>
      )}

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {items.map((item) => (
          <Card key={item.id} variant="default" className="border border-navy/20 flex flex-col justify-between">
            <div>
              <div className="flex items-start justify-between mb-2">
                <div>
                  <h3 className="text-2xl font-bold font-devanagari text-navy">
                    {item.lexical_entry.headword}
                  </h3>
                  {item.lexical_entry.romanization && (
                    <p className="font-mono text-xs text-navy/60">
                      /{item.lexical_entry.romanization}/
                    </p>
                  )}
                </div>
                <Badge variant="pos">{item.lexical_entry.language_code.toUpperCase()}</Badge>
              </div>

              {item.lexical_entry.primary_translation && (
                <div className="bg-navy text-cream px-3 py-1 font-devanagari text-sm font-semibold inline-block mb-3">
                  {item.lexical_entry.primary_translation}
                </div>
              )}

              {item.lexical_entry.primary_definition && (
                <p className="text-xs text-navy/80 line-clamp-2 mb-4 leading-relaxed font-sans">
                  {item.lexical_entry.primary_definition}
                </p>
              )}
            </div>

            <div className="border-t border-navy/10 pt-3 flex items-center justify-between">
              <span className="font-mono text-[10px] text-navy/50">
                Added {new Date(item.added_at).toLocaleDateString()}
              </span>
              <div className="flex items-center space-x-2">
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={() =>
                    navigate(`/dictionary?q=${encodeURIComponent(item.lexical_entry.headword)}`)
                  }
                >
                  VIEW
                </Button>
                <Button
                  variant="danger"
                  size="sm"
                  onClick={() => handleRemove(item.lexical_entry.id)}
                >
                  REMOVE
                </Button>
              </div>
            </div>
          </Card>
        ))}
      </div>
    </div>
  );
};
