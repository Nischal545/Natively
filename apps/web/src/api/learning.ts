import { apiClient } from './client';

export interface SavedWordEntry {
  id: string;
  headword: string;
  romanization?: string;
  language_code: string;
  entry_type: string;
  primary_definition?: string;
  primary_translation?: string;
}

export interface CollectionItem {
  id: string;
  lexical_entry: SavedWordEntry;
  user_custom_note?: string;
  added_at: string;
}

export interface VocabularyDeck {
  id: string;
  title: string;
  description?: string;
  source_language_code: string;
  target_language_code: string;
  is_public: boolean;
  items_count: number;
  created_at: string;
  updated_at: string;
}

export interface VocabularyDeckDetail extends VocabularyDeck {
  items: CollectionItem[];
}

export interface LearningStats {
  total_collections: number;
  total_saved_words: number;
  cards_due_today: number;
  total_reviews_done: number;
}

export const fetchCollections = async (): Promise<VocabularyDeck[]> => {
  return apiClient<VocabularyDeck[]>('/learning/collections/');
};

export const createCollection = async (data: {
  title: string;
  description?: string;
  source_language?: string;
  target_language?: string;
  is_public?: boolean;
}): Promise<VocabularyDeck> => {
  return apiClient<VocabularyDeck>('/learning/collections/', {
    method: 'POST',
    body: JSON.stringify(data),
  });
};

export const fetchCollectionDetail = async (id: string): Promise<VocabularyDeckDetail> => {
  return apiClient<VocabularyDeckDetail>(`/learning/collections/${id}/`);
};

export const deleteCollection = async (id: string): Promise<{ message: string }> => {
  return apiClient(`/learning/collections/${id}/`, {
    method: 'DELETE',
  });
};

export const addWordToCollection = async (
  collectionId: string,
  lexicalEntryId: string,
  customNote?: string
): Promise<CollectionItem> => {
  return apiClient<CollectionItem>(`/learning/collections/${collectionId}/items/`, {
    method: 'POST',
    body: JSON.stringify({
      lexical_entry_id: lexicalEntryId,
      user_custom_note: customNote,
    }),
  });
};

export const removeWordFromCollection = async (
  collectionId: string,
  itemId: string
): Promise<{ message: string }> => {
  return apiClient(`/learning/collections/${collectionId}/items/${itemId}/`, {
    method: 'DELETE',
  });
};

export const fetchFavorites = async (): Promise<CollectionItem[]> => {
  return apiClient<CollectionItem[]>('/learning/favorites/');
};

export const toggleFavoriteWord = async (
  lexicalEntryId: string
): Promise<{ is_saved: boolean; message: string }> => {
  return apiClient<{ is_saved: boolean; message: string }>('/learning/favorites/', {
    method: 'POST',
    body: JSON.stringify({ lexical_entry_id: lexicalEntryId }),
  });
};

export const fetchLearningStats = async (): Promise<LearningStats> => {
  return apiClient<LearningStats>('/learning/stats/');
};
