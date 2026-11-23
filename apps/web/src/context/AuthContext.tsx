import React, { createContext, useContext, useState, useEffect } from 'react';
import {
  UserProfile,
  getUserProfile,
  loginUser,
  registerUser,
  logoutUser,
} from '../api/auth';
import { getAccessToken } from '../api/client';

interface AuthContextType {
  user: UserProfile | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  sourceLanguage: string;
  targetLanguage: string;
  setSourceLanguage: (lang: string) => void;
  setTargetLanguage: (lang: string) => void;
  swapLanguages: () => void;
  login: (email: string, pass: string) => Promise<void>;
  register: (email: string, username: string, pass: string, nativeLang?: string) => Promise<void>;
  logout: () => void;
  refreshProfile: () => Promise<void>;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<UserProfile | null>(null);
  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [sourceLanguage, setSourceLanguage] = useState<string>('ne');
  const [targetLanguage, setTargetLanguage] = useState<string>('en');

  const refreshProfile = async () => {
    try {
      if (getAccessToken()) {
        const profile = await getUserProfile();
        setUser(profile);
        if (profile.native_language) {
          setSourceLanguage(profile.native_language.code);
        }
        if (profile.target_languages && profile.target_languages.length > 0) {
          setTargetLanguage(profile.target_languages[0].code);
        }
      } else {
        setUser(null);
      }
    } catch {
      setUser(null);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    refreshProfile();
  }, []);

  const login = async (email: string, pass: string) => {
    const res = await loginUser({ email, password: pass });
    setUser(res.user);
    if (res.user.native_language) {
      setSourceLanguage(res.user.native_language.code);
    }
  };

  const register = async (email: string, username: string, pass: string, nativeLang?: string) => {
    const res = await registerUser({
      email,
      username,
      password: pass,
      native_language_code: nativeLang,
    });
    setUser(res.user);
    if (nativeLang) {
      setSourceLanguage(nativeLang);
    }
  };

  const logout = () => {
    logoutUser();
    setUser(null);
  };

  const swapLanguages = () => {
    setSourceLanguage(targetLanguage);
    setTargetLanguage(sourceLanguage);
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        isAuthenticated: !!user,
        isLoading,
        sourceLanguage,
        targetLanguage,
        setSourceLanguage,
        setTargetLanguage,
        swapLanguages,
        login,
        register,
        logout,
        refreshProfile,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};
