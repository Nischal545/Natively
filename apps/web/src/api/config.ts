import { apiClient } from './client';

export interface PublicConfig {
  app_name: string;
  version: string;
  advertising_contact_email: string;
  default_source_language: string;
  default_target_language: string;
}

export const fetchPublicConfig = async (): Promise<PublicConfig> => {
  return apiClient<PublicConfig>('/config/public/');
};
