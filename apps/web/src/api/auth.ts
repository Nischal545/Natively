import { apiClient, setAuthTokens, clearAuthTokens } from './client';

export interface UserProfile {
  id: string;
  email: string;
  username: string;
  role: string;
  is_verified: boolean;
  profile?: {
    display_name?: string;
    bio?: string;
    avatar_url?: string;
  };
  native_language?: {
    id: string;
    code: string;
    name: string;
    native_name: string;
  };
  target_languages?: Array<{
    id: string;
    code: string;
    name: string;
    native_name: string;
    proficiency_level: string;
  }>;
}

export interface AuthResponse {
  tokens: {
    access: string;
    refresh: string;
  };
  user: UserProfile;
  message?: string;
}

export const registerUser = async (data: {
  email: string;
  username: string;
  password: string;
  native_language_code?: string;
}): Promise<AuthResponse> => {
  const res = await apiClient<AuthResponse>('/auth/register/', {
    method: 'POST',
    body: JSON.stringify(data),
  });
  if (res.tokens) {
    setAuthTokens(res.tokens.access, res.tokens.refresh);
  }
  return res;
};

export const loginUser = async (data: {
  email: string;
  password: string;
}): Promise<AuthResponse> => {
  const res = await apiClient<AuthResponse>('/auth/login/', {
    method: 'POST',
    body: JSON.stringify(data),
  });
  if (res.tokens) {
    setAuthTokens(res.tokens.access, res.tokens.refresh);
  }
  return res;
};

export const verifyEmail = async (token: string): Promise<{ message: string }> => {
  return apiClient('/auth/verify-email/', {
    method: 'POST',
    body: JSON.stringify({ token }),
  });
};

export const getUserProfile = async (): Promise<UserProfile> => {
  return apiClient<UserProfile>('/auth/profile/');
};

export const updateUserProfile = async (data: {
  display_name?: string;
  bio?: string;
}): Promise<UserProfile> => {
  return apiClient<UserProfile>('/auth/profile/', {
    method: 'PATCH',
    body: JSON.stringify(data),
  });
};

export const addUserLanguage = async (data: {
  language_code: string;
  preference_type: 'native' | 'target_learning';
  proficiency_level?: string;
}): Promise<any> => {
  return apiClient('/auth/languages/', {
    method: 'POST',
    body: JSON.stringify(data),
  });
};

export const removeUserLanguage = async (preferenceId: string): Promise<any> => {
  return apiClient(`/auth/languages/${preferenceId}/`, {
    method: 'DELETE',
  });
};

export const changePassword = async (data: {
  old_password: string;
  new_password: string;
}): Promise<{ message: string }> => {
  return apiClient('/auth/change-password/', {
    method: 'POST',
    body: JSON.stringify(data),
  });
};

export const deleteAccount = async (data: {
  confirmation: string;
}): Promise<{ message: string }> => {
  return apiClient('/auth/delete-account/', {
    method: 'POST',
    body: JSON.stringify(data),
  });
};

export const logoutUser = () => {
  clearAuthTokens();
};
