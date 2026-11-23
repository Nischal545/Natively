/**
 * Natively Web API Client
 * Configured fetch wrapper with JWT token management, automatic Authorization headers,
 * and standard error response formatting.
 */

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api/v1';

export interface ApiResponse<T = any> {
  data: T;
  status: number;
}

export interface ApiError {
  message: string;
  code?: string;
  details?: any;
}

export const getAccessToken = (): string | null => {
  return localStorage.getItem('natively_access_token');
};

export const getRefreshToken = (): string | null => {
  return localStorage.getItem('natively_refresh_token');
};

export const setAuthTokens = (access: string, refresh: string) => {
  localStorage.setItem('natively_access_token', access);
  localStorage.setItem('natively_refresh_token', refresh);
};

export const clearAuthTokens = () => {
  localStorage.removeItem('natively_access_token');
  localStorage.removeItem('natively_refresh_token');
};

export async function apiClient<T = any>(
  endpoint: string,
  options: RequestInit = {}
): Promise<T> {
  const url = endpoint.startsWith('http') ? endpoint : `${API_BASE_URL}${endpoint.startsWith('/') ? '' : '/'}${endpoint}`;
  
  const headers: Record<string, string> = {
    'Content-Type': 'application/json',
    ...(options.headers as Record<string, string>),
  };

  const token = getAccessToken();
  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  }

  const response = await fetch(url, {
    ...options,
    headers,
  });

  // Handle 401 Unauthorized / Token Expiry
  if (response.status === 401 && getRefreshToken()) {
    // Attempt token refresh
    try {
      const refreshRes = await fetch(`${API_BASE_URL}/auth/token/refresh/`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ refresh: getRefreshToken() }),
      });
      if (refreshRes.ok) {
        const refreshData = await refreshRes.json();
        setAuthTokens(refreshData.access, refreshData.refresh || getRefreshToken()!);
        headers['Authorization'] = `Bearer ${refreshData.access}`;
        // Retry original request
        const retryRes = await fetch(url, { ...options, headers });
        if (!retryRes.ok) {
          throw new Error('Request failed after token refresh');
        }
        return retryRes.json();
      } else {
        clearAuthTokens();
      }
    } catch {
      clearAuthTokens();
    }
  }

  if (!response.ok) {
    let errorData: any = {};
    try {
      errorData = await response.json();
    } catch {
      errorData = { error: response.statusText };
    }

    const errorMessage =
      errorData.message ||
      errorData.error ||
      errorData.detail ||
      (errorData.details ? JSON.stringify(errorData.details) : 'An unexpected error occurred.');

    const error: ApiError = {
      message: errorMessage,
      code: errorData.code,
      details: errorData.details || errorData,
    };
    throw error;
  }

  // Handle 204 No Content
  if (response.status === 204) {
    return {} as T;
  }

  return response.json();
}
