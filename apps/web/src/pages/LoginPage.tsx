import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { Input } from '../components/ui/Input';
import { Button } from '../components/ui/Button';
import { Card } from '../components/ui/Card';

export const LoginPage: React.FC = () => {
  const { login } = useAuth();
  const navigate = useNavigate();

  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setIsLoading(true);

    try {
      await login(email, password);
      navigate('/dashboard');
    } catch (err: any) {
      setError(err.message || 'Login failed. Please check your credentials.');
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
              LEARNER ACCESS
            </span>
            <h1 className="text-2xl font-bold tracking-tight text-navy mt-1">
              Sign In to Natively
            </h1>
            <p className="text-xs text-navy/60 font-mono mt-1">
              Access your saved words, vocabulary decks, and search history.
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
              label="Password"
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="••••••••"
              required
            />

            <div className="pt-2">
              <Button variant="primary" size="md" fullWidth type="submit" isLoading={isLoading}>
                AUTHENTICATE
              </Button>
            </div>
          </form>

          <div className="mt-6 pt-4 border-t border-navy/10 text-center font-mono text-xs text-navy/70">
            <span>Don't have an account? </span>
            <Link to="/register" className="text-primaryRed font-bold hover:underline">
              REGISTER HERE
            </Link>
          </div>
        </Card>
      </div>
    </div>
  );
};
