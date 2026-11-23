import React, { useEffect, useState } from 'react';
import {
  fetchCollections,
  createCollection,
  fetchCollectionDetail,
  deleteCollection,
  removeWordFromCollection,
  VocabularyDeck,
  VocabularyDeckDetail,
} from '../api/learning';
import { Card } from '../components/ui/Card';
import { Button } from '../components/ui/Button';
import { Badge } from '../components/ui/Badge';
import { Input } from '../components/ui/Input';

export const CollectionsPage: React.FC = () => {
  const [collections, setCollections] = useState<VocabularyDeck[]>([]);
  const [selectedDeck, setSelectedDeck] = useState<VocabularyDeckDetail | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [modalOpen, setModalOpen] = useState(false);

  // Form states
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [formLoading, setFormLoading] = useState(false);

  const loadDecks = () => {
    setIsLoading(true);
    fetchCollections()
      .then((data) => setCollections(data))
      .finally(() => setIsLoading(false));
  };

  useEffect(() => {
    loadDecks();
  }, []);

  const handleCreateCollection = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!title.trim()) return;
    setFormLoading(true);
    try {
      await createCollection({
        title: title.trim(),
        description: description.trim(),
        source_language: 'ne',
        target_language: 'en',
      });
      setTitle('');
      setDescription('');
      setModalOpen(false);
      loadDecks();
    } catch {
      alert('Failed to create vocabulary deck.');
    } finally {
      setFormLoading(false);
    }
  };

  const handleSelectDeck = async (id: string) => {
    try {
      const detail = await fetchCollectionDetail(id);
      setSelectedDeck(detail);
    } catch {
      alert('Failed to load collection details.');
    }
  };

  const handleDeleteDeck = async (id: string) => {
    if (!confirm('Are you sure you want to delete this collection?')) return;
    try {
      await deleteCollection(id);
      setSelectedDeck(null);
      loadDecks();
    } catch {
      alert('Failed to delete collection.');
    }
  };

  const handleRemoveWord = async (collectionId: string, itemId: string) => {
    try {
      await removeWordFromCollection(collectionId, itemId);
      handleSelectDeck(collectionId);
      loadDecks();
    } catch {
      alert('Failed to remove word.');
    }
  };

  return (
    <div className="max-w-6xl mx-auto px-4 py-8">
      {/* Header */}
      <div className="border-b border-navy/15 pb-4 mb-6 flex items-center justify-between">
        <div>
          <span className="font-mono text-xs uppercase tracking-widest text-primaryRed font-bold">
            STUDY DECKS // CURATED LEXICONS
          </span>
          <h1 className="text-3xl font-extrabold text-navy tracking-tight mt-1">
            Vocabulary Collections
          </h1>
        </div>
        <Button variant="primary" size="sm" onClick={() => setModalOpen(true)}>
          NEW COLLECTION
        </Button>
      </div>

      {isLoading && (
        <p className="font-mono text-xs uppercase tracking-widest text-navy/50 py-12 text-center animate-pulse">
          LOADING VOCABULARY DECKS...
        </p>
      )}

      {/* Main Grid: Collections List + Selected Deck Detail */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Decks Column */}
        <div className="lg:col-span-1 space-y-4">
          <p className="font-mono text-xs uppercase tracking-wider text-navy/60 font-semibold">
            YOUR DECKS ({collections.length})
          </p>
          {collections.length === 0 && !isLoading && (
            <Card variant="default" className="text-center py-8 border-dashed">
              <p className="text-xs font-mono text-navy/60 mb-3">No collections created yet.</p>
              <Button variant="primary" size="sm" onClick={() => setModalOpen(true)}>
                CREATE FIRST DECK
              </Button>
            </Card>
          )}

          {collections.map((deck) => (
            <div
              key={deck.id}
              onClick={() => handleSelectDeck(deck.id)}
              className={`p-4 border cursor-pointer transition-all ${
                selectedDeck?.id === deck.id
                  ? 'border-primaryRed bg-primaryRed/5'
                  : 'border-navy/20 hover:border-navy bg-cream/50'
              }`}
            >
              <div className="flex items-start justify-between">
                <h3 className="font-bold text-navy text-sm font-sans">{deck.title}</h3>
                <Badge variant="pos">{deck.items_count} WORDS</Badge>
              </div>
              {deck.description && (
                <p className="text-xs text-navy/70 mt-1 line-clamp-1">{deck.description}</p>
              )}
              <div className="mt-3 flex items-center justify-between font-mono text-[10px] text-navy/50">
                <span>
                  {deck.source_language_code.toUpperCase()} ➔ {deck.target_language_code.toUpperCase()}
                </span>
                <span>{new Date(deck.created_at).toLocaleDateString()}</span>
              </div>
            </div>
          ))}
        </div>

        {/* Selected Deck Detail Column */}
        <div className="lg:col-span-2">
          {selectedDeck ? (
            <Card variant="default" className="border-2 border-navy">
              <div className="border-b border-navy/15 pb-4 mb-4 flex items-start justify-between">
                <div>
                  <div className="flex items-center space-x-2">
                    <h2 className="text-2xl font-bold text-navy">{selectedDeck.title}</h2>
                    <Badge variant="pos">{selectedDeck.items.length} WORDS</Badge>
                  </div>
                  {selectedDeck.description && (
                    <p className="text-xs text-navy/70 mt-1">{selectedDeck.description}</p>
                  )}
                </div>
                <Button
                  variant="danger"
                  size="sm"
                  onClick={() => handleDeleteDeck(selectedDeck.id)}
                >
                  DELETE DECK
                </Button>
              </div>

              {selectedDeck.items.length === 0 ? (
                <p className="font-mono text-xs text-navy/50 py-8 text-center">
                  This deck has no words yet. Save words from the dictionary search results!
                </p>
              ) : (
                <div className="divide-y divide-navy/10">
                  {selectedDeck.items.map((item) => (
                    <div key={item.id} className="py-3 flex items-center justify-between">
                      <div>
                        <div className="flex items-center space-x-2">
                          <span className="font-devanagari text-lg font-bold text-navy">
                            {item.lexical_entry.headword}
                          </span>
                          {item.lexical_entry.romanization && (
                            <span className="font-mono text-xs text-navy/50">
                              /{item.lexical_entry.romanization}/
                            </span>
                          )}
                        </div>
                        {item.lexical_entry.primary_translation && (
                          <p className="text-xs font-semibold text-primaryRed">
                            {item.lexical_entry.primary_translation}
                          </p>
                        )}
                        {item.user_custom_note && (
                          <p className="text-[11px] text-navy/60 italic font-mono mt-0.5">
                            Note: {item.user_custom_note}
                          </p>
                        )}
                      </div>

                      <Button
                        variant="danger"
                        size="sm"
                        onClick={() => handleRemoveWord(selectedDeck.id, item.id)}
                      >
                        REMOVE
                      </Button>
                    </div>
                  ))}
                </div>
              )}
            </Card>
          ) : (
            <Card variant="default" className="text-center py-16 border-dashed">
              <p className="font-mono text-sm text-navy/50">
                Select a collection on the left to inspect its lexical entries.
              </p>
            </Card>
          )}
        </div>
      </div>

      {/* Create Modal */}
      {modalOpen && (
        <div className="fixed inset-0 z-50 bg-navy/60 backdrop-blur-xs flex items-center justify-center p-4">
          <div className="w-full max-w-md bg-cream border-2 border-navy p-6 shadow-2xl">
            <h3 className="font-mono text-sm uppercase tracking-wider text-primaryRed font-bold mb-1">
              NEW VOCABULARY COLLECTION
            </h3>
            <p className="text-xs text-navy/60 font-mono mb-4">
              Curate a specialized study deck for vocabulary retention.
            </p>

            <form onSubmit={handleCreateCollection} className="space-y-4">
              <Input
                label="Deck Title"
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                placeholder="e.g. Nepali Daily Essentials, Food & Spices"
                required
              />

              <div>
                <label className="block text-[11px] font-mono uppercase text-navy/70 mb-1">
                  Description
                </label>
                <textarea
                  value={description}
                  onChange={(e) => setDescription(e.target.value)}
                  rows={3}
                  placeholder="Optional context for this collection..."
                  className="w-full bg-cream border border-navy/30 px-3 py-2 text-xs font-mono focus:outline-none focus:border-navy"
                />
              </div>

              <div className="flex items-center justify-end space-x-3 pt-2">
                <Button
                  variant="ghost"
                  size="sm"
                  type="button"
                  onClick={() => setModalOpen(false)}
                >
                  CANCEL
                </Button>
                <Button variant="primary" size="sm" type="submit" isLoading={formLoading}>
                  CREATE DECK
                </Button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};
