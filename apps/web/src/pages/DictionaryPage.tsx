import React, { useState, useEffect, useRef } from 'react';
import { useSearchParams } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import {
  searchDictionary,
  getSearchSuggestions,
  submitContentReport,
  DictionarySearchResult,
  SearchSuggestion,
} from '../api/dictionary';
import { toggleFavoriteWord, fetchFavorites } from '../api/learning';
import { Button } from '../components/ui/Button';
import { Card } from '../components/ui/Card';
import { Badge } from '../components/ui/Badge';

export const DictionaryPage: React.FC = () => {
  const [searchParams, setSearchParams] = useSearchParams();
  const { sourceLanguage, targetLanguage, swapLanguages, isAuthenticated } = useAuth();

  const initialQuery = searchParams.get('q') || '';
  const [query, setQuery] = useState(initialQuery);
  const [suggestions, setSuggestions] = useState<SearchSuggestion[]>([]);
  const [showSuggestions, setShowSuggestions] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [result, setResult] = useState<DictionarySearchResult | null>(null);
  const [error, setError] = useState<string | null>(null);

  // Favorite status
  const [isSaved, setIsSaved] = useState<boolean>(false);
  const [savingLoading, setSavingLoading] = useState<boolean>(false);

  // Report modal state
  const [reportModalOpen, setReportModalOpen] = useState(false);
  const [reportType, setReportType] = useState<'lexical_error' | 'offensive_content' | 'bug'>('lexical_error');
  const [reportDesc, setReportDesc] = useState('');
  const [reportSuccess, setReportSuccess] = useState(false);
  const [reportError, setReportError] = useState<string | null>(null);

  const debounceTimer = useRef<any>(null);

  // Perform search on mount if ?q= is present
  useEffect(() => {
    if (initialQuery) {
      handleSearch(initialQuery);
    }
  }, [initialQuery]);

  // Check if current result word is in favorites
  useEffect(() => {
    if (result && isAuthenticated) {
      fetchFavorites()
        .then((items) => {
          const found = items.some((item) => item.lexical_entry.id === result.id);
          setIsSaved(found);
        })
        .catch(() => setIsSaved(false));
    }
  }, [result, isAuthenticated]);

  // Handle autocomplete debounce
  const handleQueryChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const val = e.target.value;
    setQuery(val);

    if (debounceTimer.current) clearTimeout(debounceTimer.current);

    if (val.trim().length > 0) {
      debounceTimer.current = setTimeout(async () => {
        try {
          const suggs = await getSearchSuggestions(val);
          setSuggestions(suggs);
          setShowSuggestions(true);
        } catch {
          setSuggestions([]);
        }
      }, 200);
    } else {
      setSuggestions([]);
      setShowSuggestions(false);
    }
  };

  const handleSearch = async (termToSearch: string) => {
    const term = termToSearch.trim();
    if (!term) return;

    setShowSuggestions(false);
    setIsLoading(true);
    setError(null);
    setSearchParams({ q: term });

    try {
      const data = await searchDictionary(term, sourceLanguage, targetLanguage);
      setResult(data);
    } catch (err: any) {
      setError(err.message || 'Lookup failed. Please verify connection.');
      setResult(null);
    } finally {
      setIsLoading(false);
    }
  };

  const handleToggleFavorite = async () => {
    if (!result || !isAuthenticated) return;
    setSavingLoading(true);
    try {
      const res = await toggleFavoriteWord(result.id);
      setIsSaved(res.is_saved);
    } catch {
      // Ignore or log
    } finally {
      setSavingLoading(false);
    }
  };

  const handleAudioPlay = (url?: string) => {
    if (!url) {
      alert('Audio recording not yet uploaded for this dialect.');
      return;
    }
    const audio = new Audio(url);
    audio.play().catch(() => alert('Unable to playback audio resource.'));
  };

  const handleSubmitReport = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!result) return;
    setReportError(null);

    try {
      await submitContentReport({
        target_entity_type: 'lexical_entry',
        target_entity_id: result.id,
        report_type: reportType,
        description: reportDesc,
      });
      setReportSuccess(true);
      setTimeout(() => {
        setReportSuccess(false);
        setReportModalOpen(false);
        setReportDesc('');
      }, 2000);
    } catch (err: any) {
      setReportError(err.message || 'Failed to submit report.');
    }
  };

  return (
    <div className="max-w-5xl mx-auto px-4 py-8">
      {/* Search Header Bar */}
      <div className="mb-8">
        <div className="flex flex-col sm:flex-row items-center justify-between gap-3 mb-4">
          <div className="flex items-center space-x-2 font-mono text-xs text-navy/70">
            <span className="font-semibold text-navy">PAIR:</span>
            <span className="border border-navy/20 px-2 py-0.5 bg-cream">
              {sourceLanguage.toUpperCase()}
            </span>
            <span>➔</span>
            <span className="border border-navy/20 px-2 py-0.5 bg-cream">
              {targetLanguage.toUpperCase()}
            </span>
            <Button variant="ghost" size="sm" onClick={swapLanguages}>
              SWAP
            </Button>
          </div>

          <div className="font-mono text-xs text-navy/60">
            <span>ENGINE: MULTILINGUAL 3NF // NFC NORMALIZED</span>
          </div>
        </div>

        {/* Input Form with Autocomplete Dropdown */}
        <div className="relative">
          <form
            onSubmit={(e) => {
              e.preventDefault();
              handleSearch(query);
            }}
            className="flex flex-col sm:flex-row gap-2"
          >
            <input
              type="text"
              value={query}
              onChange={handleQueryChange}
              onFocus={() => query.trim() && setShowSuggestions(true)}
              placeholder="Search term or phrase in Devanagari or English (e.g. पानी, spring, घर)..."
              className="flex-1 bg-cream border-2 border-navy px-4 py-3 text-base text-navy font-devanagari focus:outline-none focus:border-primaryRed"
            />
            <Button variant="primary" size="lg" type="submit" isLoading={isLoading}>
              SEARCH
            </Button>
          </form>

          {/* Autocomplete Suggestions Dropdown */}
          {showSuggestions && suggestions.length > 0 && (
            <div className="absolute top-full left-0 right-0 sm:right-auto sm:w-2/3 bg-cream border-2 border-navy mt-1 shadow-lg z-30">
              {suggestions.map((s) => (
                <button
                  key={s.id}
                  onClick={() => {
                    setQuery(s.headword);
                    handleSearch(s.headword);
                  }}
                  className="w-full text-left px-4 py-2 hover:bg-navy/10 flex items-center justify-between border-b border-navy/10 last:border-none"
                >
                  <span className="font-devanagari text-base font-semibold text-navy">
                    {s.headword}
                  </span>
                  <span className="font-mono text-xs text-navy/50">
                    {s.romanization || s.language}
                  </span>
                </button>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* Loading state */}
      {isLoading && (
        <div className="py-16 text-center">
          <p className="font-mono text-sm uppercase tracking-widest text-navy/60 animate-pulse">
            SEARCHING MASTER LEXICAL GRAPH & EXECUTING PIPELINE...
          </p>
        </div>
      )}

      {/* Error state */}
      {error && !isLoading && (
        <Card variant="accent" className="my-6">
          <p className="font-mono text-xs uppercase text-primaryRed font-bold mb-1">
            SEARCH NOTICE
          </p>
          <p className="text-sm text-navy">{error}</p>
        </Card>
      )}

      {/* Search Result View */}
      {result && !isLoading && (
        <div className="space-y-6">
          {/* Main Word Header Card */}
          <Card variant="default" className="border-2 border-navy">
            <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-4 pb-6 border-b border-navy/15">
              <div>
                <div className="flex items-center space-x-3 mb-2">
                  <h1 className="text-4xl sm:text-5xl font-black text-navy font-devanagari tracking-tight">
                    {result.headword}
                  </h1>
                  <Badge variant="pos">{result.entry_type}</Badge>
                </div>

                {/* Phonetics and Romanization */}
                <div className="flex flex-wrap items-center gap-3 font-mono text-xs text-navy/70">
                  {result.romanization && (
                    <span className="bg-navy/5 px-2 py-0.5 border border-navy/10">
                      /{result.romanization}/
                    </span>
                  )}
                  {result.phonetics_ipa && (
                    <span className="text-mutedBlue font-medium">IPA: {result.phonetics_ipa}</span>
                  )}
                  {result.pronunciations && result.pronunciations.length > 0 && (
                    <Button
                      variant="ghost"
                      size="sm"
                      onClick={() => handleAudioPlay(result.pronunciations[0].audio?.file_url)}
                      className="!text-[10px]"
                    >
                      PLAY PRONUNCIATION
                    </Button>
                  )}
                </div>

                {result.etymology && (
                  <p className="text-xs text-navy/60 italic font-serif mt-2">
                    Origin: {result.etymology}
                  </p>
                )}
              </div>

              {/* Action Buttons */}
              <div className="flex flex-wrap items-center gap-2">
                {isAuthenticated && (
                  <Button
                    variant={isSaved ? 'secondary' : 'outline'}
                    size="sm"
                    onClick={handleToggleFavorite}
                    isLoading={savingLoading}
                  >
                    {isSaved ? 'SAVED TO FAVORITES' : 'SAVE TO FAVORITES'}
                  </Button>
                )}
                {isAuthenticated && (
                  <Button
                    variant="ghost"
                    size="sm"
                    onClick={() => setReportModalOpen(true)}
                    className="!text-navy/60 hover:!text-primaryRed"
                  >
                    REPORT
                  </Button>
                )}
              </div>
            </div>

            {/* Confidence & Source Indicator */}
            <div className="py-3 border-b border-navy/15 flex flex-wrap items-center justify-between gap-2 font-mono text-xs">
              <div className="flex items-center space-x-2">
                <Badge variant={result.confidence.is_ai_generated ? 'ai' : 'verified'}>
                  {result.confidence.is_ai_generated
                    ? 'AI SYNTHESIZED'
                    : 'VERIFIED LEXICOGRAPHY'}
                </Badge>
                <span className="text-navy/70">
                  CONFIDENCE: {Math.round(result.confidence.score * 100)}%
                </span>
              </div>
              <span className="text-[11px] text-navy/50">{result.confidence.notice}</span>
            </div>

            {/* Meanings & Senses */}
            <div className="py-6 space-y-8">
              <h2 className="font-mono text-xs uppercase tracking-widest text-navy/60 font-semibold">
                DEFINITIONS & MEANING-LEVEL TRANSLATIONS
              </h2>

              {result.meanings.map((meaning, idx) => (
                <div key={meaning.id || idx} className="space-y-3">
                  <div className="flex items-center space-x-2">
                    <span className="font-mono text-xs font-bold text-primaryRed">
                      {idx + 1}.
                    </span>
                    <Badge variant="pos">{meaning.part_of_speech.code}</Badge>
                    <span className="font-mono text-xs uppercase text-navy/50">
                      [{meaning.register}]
                    </span>
                  </div>

                  {/* Definition */}
                  <p className="text-base sm:text-lg font-medium text-navy leading-relaxed font-sans pl-5 border-l-2 border-primaryRed/40">
                    {meaning.definition_text}
                  </p>

                  {/* Translations */}
                  {meaning.translations.length > 0 && (
                    <div className="pl-5 pt-1 space-y-1">
                      <p className="font-mono text-[11px] uppercase tracking-wider text-navy/60">
                        TRANSLATIONS ({result.target_language.name.toUpperCase()}):
                      </p>
                      <div className="flex flex-wrap gap-2">
                        {meaning.translations.map((trans) => (
                          <div
                            key={trans.id}
                            className="bg-navy text-cream px-3 py-1 font-devanagari text-sm font-semibold flex items-center space-x-2"
                          >
                            <span>{trans.translated_text}</span>
                            {trans.transliteration && (
                              <span className="font-mono text-[10px] text-cream/60">
                                ({trans.transliteration})
                              </span>
                            )}
                          </div>
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Example sentences */}
                  {meaning.examples.length > 0 && (
                    <div className="pl-5 pt-2 space-y-2">
                      <p className="font-mono text-[11px] uppercase tracking-wider text-navy/60">
                        EXAMPLES:
                      </p>
                      {meaning.examples.map((ex) => (
                        <div
                          key={ex.id}
                          className="p-3 bg-navy/5 border-l-2 border-navy text-sm space-y-1"
                        >
                          <p className="font-devanagari font-medium text-navy">
                            {ex.sentence_native}
                          </p>
                          <p className="text-xs text-navy/70 italic">
                            {ex.sentence_translation}
                          </p>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              ))}
            </div>

            {/* Grammar Explanations */}
            {result.grammar_explanations.length > 0 && (
              <div className="py-6 border-t border-navy/15 space-y-3">
                <h3 className="font-mono text-xs uppercase tracking-widest text-navy/60 font-semibold">
                  GRAMMATICAL STRUCTURE & NOTES
                </h3>
                {result.grammar_explanations.map((g) => (
                  <div key={g.id} className="p-4 bg-navy/5 border border-navy/15 text-xs">
                    <p className="font-mono font-bold text-navy uppercase mb-1">
                      {g.grammatical_category}
                    </p>
                    <p className="text-navy/80 leading-relaxed">{g.explanation_text}</p>
                  </div>
                ))}
              </div>
            )}

            {/* Synonyms & Antonyms */}
            {(result.synonyms.length > 0 || result.antonyms.length > 0) && (
              <div className="py-6 border-t border-navy/15 grid grid-cols-1 sm:grid-cols-2 gap-6">
                {result.synonyms.length > 0 && (
                  <div>
                    <h4 className="font-mono text-xs uppercase tracking-widest text-navy/60 font-semibold mb-2">
                      SYNONYMS
                    </h4>
                    <div className="flex flex-wrap gap-1.5">
                      {result.synonyms.map((s) => (
                        <button
                          key={s.headword}
                          onClick={() => handleSearch(s.headword)}
                          className="px-2.5 py-1 border border-navy/20 text-xs font-devanagari hover:border-primaryRed hover:text-primaryRed transition-colors"
                        >
                          {s.headword}
                        </button>
                      ))}
                    </div>
                  </div>
                )}

                {result.antonyms.length > 0 && (
                  <div>
                    <h4 className="font-mono text-xs uppercase tracking-widest text-navy/60 font-semibold mb-2">
                      ANTONYMS
                    </h4>
                    <div className="flex flex-wrap gap-1.5">
                      {result.antonyms.map((a) => (
                        <button
                          key={a.headword}
                          onClick={() => handleSearch(a.headword)}
                          className="px-2.5 py-1 border border-primaryRed/30 text-xs font-devanagari text-primaryRed hover:bg-primaryRed hover:text-cream transition-colors"
                        >
                          {a.headword}
                        </button>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            )}
          </Card>
        </div>
      )}

      {/* Content Report Modal */}
      {reportModalOpen && (
        <div className="fixed inset-0 z-50 bg-navy/60 backdrop-blur-xs flex items-center justify-center p-4">
          <div className="w-full max-w-lg bg-cream border-2 border-navy p-6 shadow-2xl">
            <h3 className="font-mono text-sm uppercase tracking-wider text-primaryRed font-bold mb-1">
              REPORT CONTENT ISSUE
            </h3>
            <p className="text-xs text-navy/70 mb-4 font-mono">
              Help us refine the lexical accuracy of "{result?.headword}".
            </p>

            {reportSuccess ? (
              <p className="p-3 bg-navy text-cream font-mono text-xs">
                THANK YOU. REPORT SUBMITTED FOR REVIEW.
              </p>
            ) : (
              <form onSubmit={handleSubmitReport} className="space-y-4">
                {reportError && (
                  <p className="text-xs text-primaryRed font-mono">{reportError}</p>
                )}

                <div>
                  <label className="block text-[11px] font-mono uppercase text-navy/70 mb-1">
                    ISSUE TYPE
                  </label>
                  <select
                    value={reportType}
                    onChange={(e: any) => setReportType(e.target.value)}
                    className="w-full bg-cream border border-navy px-3 py-2 text-xs font-mono"
                  >
                    <option value="lexical_error">Inaccurate Definition or Translation</option>
                    <option value="offensive_content">Offensive or Inappropriate Content</option>
                    <option value="bug">Software or Audio Playback Bug</option>
                  </select>
                </div>

                <div>
                  <label className="block text-[11px] font-mono uppercase text-navy/70 mb-1">
                    CORRECTION DETAILS
                  </label>
                  <textarea
                    value={reportDesc}
                    onChange={(e) => setReportDesc(e.target.value)}
                    rows={4}
                    placeholder="Describe the discrepancy or proposed translation..."
                    className="w-full bg-cream border border-navy px-3 py-2 text-xs font-mono focus:outline-none focus:border-primaryRed"
                    required
                  />
                </div>

                <div className="flex items-center justify-end space-x-3 pt-2">
                  <Button
                    variant="ghost"
                    size="sm"
                    type="button"
                    onClick={() => setReportModalOpen(false)}
                  >
                    CANCEL
                  </Button>
                  <Button variant="primary" size="sm" type="submit">
                    SUBMIT REPORT
                  </Button>
                </div>
              </form>
            )}
          </div>
        </div>
      )}
    </div>
  );
};
