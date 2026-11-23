import React, { useState } from 'react';
import { useAuth } from '../context/AuthContext';
import { translateSentence, SentenceTranslationResult } from '../api/dictionary';
import { Button } from '../components/ui/Button';
import { Card } from '../components/ui/Card';
import { Badge } from '../components/ui/Badge';

export const TranslatePage: React.FC = () => {
  const { sourceLanguage, targetLanguage, swapLanguages } = useAuth();
  const [sourceText, setSourceText] = useState('');
  const [result, setResult] = useState<SentenceTranslationResult | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [copied, setCopied] = useState(false);

  const handleTranslate = async (e?: React.FormEvent) => {
    if (e) e.preventDefault();
    if (!sourceText.trim()) return;

    setIsLoading(true);
    setError(null);

    try {
      const data = await translateSentence(
        sourceText.trim(),
        sourceLanguage,
        targetLanguage
      );
      setResult(data);
    } catch (err: any) {
      setError(err.message || 'Translation failed.');
    } finally {
      setIsLoading(false);
    }
  };

  const handleCopy = () => {
    if (!result?.translated_text) return;
    navigator.clipboard.writeText(result.translated_text).then(() => {
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    });
  };

  return (
    <div className="max-w-5xl mx-auto px-4 py-8">
      {/* Title */}
      <div className="mb-6">
        <span className="font-mono text-xs uppercase tracking-widest text-primaryRed font-bold">
          MACHINE TRANSLATION // NEURAL & RULE ENGINE
        </span>
        <h1 className="text-3xl font-extrabold tracking-tight text-navy mt-1">
          Sentence & Text Translation
        </h1>
        <p className="text-xs text-navy/60 font-mono mt-1">
          Context-aware machine translation with SHA-256 persistent memory and confidence scoring.
        </p>
      </div>

      {/* Language Selector Bar */}
      <div className="flex items-center justify-between border-y border-navy/15 py-3 mb-6 font-mono text-xs">
        <div className="flex items-center space-x-2">
          <span className="font-semibold text-navy">SOURCE:</span>
          <span className="border border-navy/30 px-2 py-0.5 bg-cream uppercase">
            {sourceLanguage === 'ne' ? 'Nepali (नेपाली)' : 'English (English)'}
          </span>
        </div>

        <Button variant="ghost" size="sm" onClick={swapLanguages}>
          SWAP LANGUAGES
        </Button>

        <div className="flex items-center space-x-2">
          <span className="font-semibold text-navy">TARGET:</span>
          <span className="border border-navy/30 px-2 py-0.5 bg-cream uppercase">
            {targetLanguage === 'ne' ? 'Nepali (नेपाली)' : 'English (English)'}
          </span>
        </div>
      </div>

      {/* Translation Workspace */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-8">
        {/* Source Text Input */}
        <Card variant="default" className="border-2 border-navy p-4 flex flex-col justify-between">
          <div>
            <span className="font-mono text-[10px] uppercase text-navy/50 tracking-wider block mb-2">
              INPUT TEXT ({sourceLanguage.toUpperCase()})
            </span>
            <textarea
              value={sourceText}
              onChange={(e) => setSourceText(e.target.value)}
              placeholder={
                sourceLanguage === 'ne'
                  ? 'यहाँ नेपालीमा वाक्य लेख्नुहोस् (उदा. म घर जान्छु, शुभ प्रभात)...'
                  : 'Enter English sentences or paragraphs to translate...'
              }
              rows={8}
              className="w-full bg-cream text-navy font-devanagari text-base border-none focus:outline-none resize-none placeholder:text-navy/30"
            />
          </div>

          <div className="pt-3 border-t border-navy/10 flex items-center justify-between">
            <span className="font-mono text-[11px] text-navy/50">
              {sourceText.length} CHARACTERS
            </span>
            <Button
              variant="primary"
              size="md"
              onClick={() => handleTranslate()}
              isLoading={isLoading}
              disabled={!sourceText.trim()}
            >
              TRANSLATE
            </Button>
          </div>
        </Card>

        {/* Target Translation Output */}
        <Card variant="inverted" className="border-2 border-navy p-4 flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between mb-2">
              <span className="font-mono text-[10px] uppercase text-cream/50 tracking-wider">
                TRANSLATION ({targetLanguage.toUpperCase()})
              </span>
              {result && (
                <div className="flex items-center space-x-2">
                  <Badge variant={result.is_ai_generated ? 'ai' : 'verified'}>
                    {result.provider}
                  </Badge>
                  <span className="font-mono text-[10px] text-cream/60">
                    {Math.round(result.confidence_score * 100)}% CONFIDENCE
                  </span>
                </div>
              )}
            </div>

            {isLoading ? (
              <p className="font-mono text-sm text-cream/50 py-8 animate-pulse">
                SYNTHESIZING PARALLEL TRANSLATION...
              </p>
            ) : result ? (
              <div className="py-2">
                <p className="font-devanagari text-lg sm:text-xl font-medium text-cream leading-relaxed selection:bg-primaryRed">
                  {result.translated_text}
                </p>
              </div>
            ) : (
              <p className="text-cream/30 text-sm font-mono py-8">
                Translation output will appear here.
              </p>
            )}
          </div>

          {result && (
            <div className="pt-3 border-t border-cream/15 flex items-center justify-between">
              <span className="font-mono text-[10px] text-cream/50">
                {result.from_cache ? 'RETRIEVED FROM CACHE' : 'FRESHLY SYNTHESIZED'}
              </span>
              <Button
                variant="outline"
                size="sm"
                onClick={handleCopy}
                className="!border-cream/40 !text-cream hover:!bg-cream hover:!text-navy"
              >
                {copied ? 'COPIED' : 'COPY TRANSLATION'}
              </Button>
            </div>
          )}
        </Card>
      </div>

      {error && (
        <Card variant="accent" className="my-4">
          <p className="font-mono text-xs uppercase text-primaryRed font-bold mb-1">ERROR</p>
          <p className="text-sm text-navy">{error}</p>
        </Card>
      )}
    </div>
  );
};
