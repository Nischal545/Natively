import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { Input } from '../components/ui/Input';
import { Button } from '../components/ui/Button';
import { Card } from '../components/ui/Card';

export const RegisterPage: React.FC = () => {
  const { register } = useAuth();
  const navigate = useNavigate();

  const [email, setEmail] = useState('');
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [nativeLanguage, setNativeLanguage] = useState('ne');
  const [error, setError] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setIsLoading(true);

    try {
      await register(email, username, password, nativeLanguage);
      navigate('/dashboard');
    } catch (err: any) {
      setError(err.message || 'Registration failed. Please verify your details.');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-[75vh] flex items-center justify-center px-4 py-12">
      <div className="w-full max-w-md">
        <Card variant="default" className="border-2 border-navy">
          <div className="mb-6">
            <span className="font-mono text-[10px] uppercase tracking-widest text-primaryRed font-bold">
              JOIN PLATFORM
            </span>
            <h1 className="text-2xl font-bold tracking-tight text-navy mt-1">
              Create Your Account
            </h1>
            <p className="text-xs text-navy/60 font-mono mt-1">
              Start building your personal lexicon and vocabulary decks.
            </p>
          </div>

          {error && (
            <div className="mb-4 p-3 bg-primaryRed/10 border border-primaryRed/40 text-primaryRed text-xs font-mono">
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-4">
            <Input
              label="Email Address"
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="name@example.com"
              required
            />

            <Input
              label="Username"
              type="text"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              placeholder="linguist42"
              required
            />

            <Input
              label="Password (min 8 chars)"
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="••••••••"
              required
            />

            <div>
              <label className="block text-[11px] font-mono uppercase tracking-wider text-navy/70 mb-1.5 font-medium">
                Native Language
              </label>
              <select
                value={nativeLanguage}
                onChange={(e) => setNativeLanguage(e.target.value)}
                className="w-full bg-cream border border-navy/30 text-navy px-3.5 py-2.5 text-sm font-mono focus:outline-none focus:border-navy focus:ring-1 focus:ring-navy"
              >
                <option value="ne">Nepali (नेपाली)</option>
                <option value="en">English (English)</option>
              </select>
              <p className="mt-1 text-[11px] text-navy/50 font-mono">
                Used to tailor bilingual translations and example sentences.
              </p>
            </div>

            <div className="pt-2">
              <Button variant="primary" size="md" fullWidth type="submit" isLoading={isLoading}>
                CREATE ACCOUNT
              </Button>
            </div>
          </form>

          <div className="mt-6 pt-4 border-t border-navy/10 text-center font-mono text-xs text-navy/70">
            <span>Already registered? </span>
            <Link to="/login" className="text-primaryRed font-bold hover:underline">
              SIGN IN
            </Link>
          </div>
        </Card>
      </div>
    </div>
  );
};
