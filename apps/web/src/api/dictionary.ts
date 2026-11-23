import { apiClient } from './client';

export interface LanguageItem {
  id: string;
  iso_639_1: string;
  iso_639_3: string;
  name: string;
  native_name: string;
  script_code: string;
  script_direction: 'ltr' | 'rtl';
}

export interface MeaningTranslation {
  id: string;
  target_language: {
    code: string;
    name: string;
    native_name: string;
  };
  translated_text: string;
  transliteration?: string;
  context_notes?: string;
  confidence_score: number;
  is_verified: boolean;
  source_type: string;
}

export interface MeaningExample {
  id: string;
  sentence_native: string;
  sentence_translation: string;
  sort_order: number;
  audio_url?: string;
}

export interface LexicalMeaning {
  id: string;
  part_of_speech: {
    code: string;
    name: string;
  };
  definition_text: string;
  register: string;
  sort_order: number;
  confidence_score: number;
  source_type: string;
  translations: MeaningTranslation[];
  examples: MeaningExample[];
}

export interface GrammarNote {
  id: string;
  grammatical_category: string;
  explanation_text: string;
  gender?: string;
  number?: string;
  transitivity?: string;
}

export interface PronunciationItem {
  id: string;
  ipa_transcription?: string;
  romanization?: string;
  regional_dialect?: string;
  is_primary: boolean;
  audio?: {
    file_url: string;
    file_format: string;
    duration_ms: number;
    speaker_type: string;
  };
}

export interface LexicalRelationItem {
  headword: string;
  romanization?: string;
  confidence_score: number;
}

export interface DictionarySearchResult {
  id: string;
  headword: string;
  entry_type: 'word' | 'phrase';
  source_language: LanguageItem;
  target_language: LanguageItem;
  romanization?: string;
  phonetics_ipa?: string;
  etymology?: string;
  meanings: LexicalMeaning[];
  grammar_explanations: GrammarNote[];
  pronunciations: PronunciationItem[];
  synonyms: LexicalRelationItem[];
  antonyms: LexicalRelationItem[];
  confidence: {
    score: number;
    source_type: string;
    verification_status: string;
    is_verified: boolean;
    is_ai_generated: boolean;
    notice: string;
  };
  meta: {
    from_cache: boolean;
    suggestions: Array<{ headword: string; romanization?: string }>;
  };
  // If auto-routed as sentence
  query_type?: string;
  translation?: SentenceTranslationResult;
}

export interface SentenceTranslationResult {
  id?: string;
  source_text: string;
  translated_text: string;
  source_language: {
    code: string;
    name: string;
    native_name: string;
  };
  target_language: {
    code: string;
    name: string;
    native_name: string;
  };
  confidence_score: number;
  is_ai_generated: boolean;
  verification_status: string;
  provider: string;
  from_cache: boolean;
}

export interface SearchSuggestion {
  id: string;
  headword: string;
  romanization?: string;
  language: string;
  entry_type: string;
}

export interface SearchHistoryItem {
  id: string;
  query_text: string;
  language?: string;
  result_count: number;
  searched_at: string;
}

export const searchDictionary = async (
  query: string,
  sourceLang?: string,
  targetLang?: string
): Promise<DictionarySearchResult> => {
  const params = new URLSearchParams({ q: query });
  if (sourceLang) params.append('source', sourceLang);
  if (targetLang) params.append('target', targetLang);
  return apiClient<DictionarySearchResult>(`/dictionary/search/?${params.toString()}`);
};

export const getSearchSuggestions = async (
  prefix: string
): Promise<SearchSuggestion[]> => {
  if (!prefix || prefix.trim().length === 0) return [];
  const params = new URLSearchParams({ q: prefix.trim() });
  return apiClient<SearchSuggestion[]>(`/dictionary/suggestions/?${params.toString()}`);
};

export const translateSentence = async (
  text: string,
  sourceLang?: string,
  targetLang?: string
): Promise<SentenceTranslationResult> => {
  return apiClient<SentenceTranslationResult>('/dictionary/translate/', {
    method: 'POST',
    body: JSON.stringify({
      text,
      source_lang: sourceLang,
      target_lang: targetLang,
    }),
  });
};

export const fetchLanguages = async (): Promise<LanguageItem[]> => {
  return apiClient<LanguageItem[]>('/dictionary/languages/');
};

export const fetchSearchHistory = async (): Promise<SearchHistoryItem[]> => {
  return apiClient<SearchHistoryItem[]>('/dictionary/history/');
};

export const clearSearchHistory = async (): Promise<{ message: string }> => {
  return apiClient('/dictionary/history/', {
    method: 'DELETE',
  });
};

export const submitContentReport = async (data: {
  target_entity_type: 'lexical_entry' | 'meaning' | 'translation' | 'example_sentence';
  target_entity_id: string;
  report_type: 'lexical_error' | 'offensive_content' | 'bug';
  description: string;
}): Promise<{ message: string; report_id: string }> => {
  return apiClient('/dictionary/report/', {
    method: 'POST',
    body: JSON.stringify(data),
  });
};
