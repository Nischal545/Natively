import React, { useState } from 'react';
import { useAuth } from '../context/AuthContext';
import { updateUserProfile, addUserLanguage, removeUserLanguage } from '../api/auth';
import { Card } from '../components/ui/Card';
import { Button } from '../components/ui/Button';
import { Input } from '../components/ui/Input';
import { Badge } from '../components/ui/Badge';

export const ProfilePage: React.FC = () => {
  const { user, refreshProfile } = useAuth();

  const [displayName, setDisplayName] = useState(user?.profile?.display_name || '');
  const [bio, setBio] = useState(user?.profile?.bio || '');
  const [targetLangCode, setTargetLangCode] = useState('en');
  const [targetProficiency, setTargetProficiency] = useState('beginner');

  const [isUpdating, setIsUpdating] = useState(false);
  const [successMsg, setSuccessMsg] = useState<string | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  const handleUpdateProfile = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsUpdating(true);
    setSuccessMsg(null);
    setErrorMsg(null);

    try {
      await updateUserProfile({ display_name: displayName, bio });
      await refreshProfile();
      setSuccessMsg('Profile updated successfully.');
      setTimeout(() => setSuccessMsg(null), 3000);
    } catch (err: any) {
      setErrorMsg(err.message || 'Failed to update profile.');
    } finally {
      setIsUpdating(false);
    }
  };

  const handleAddTargetLanguage = async () => {
    try {
      await addUserLanguage({
        language_code: targetLangCode,
        preference_type: 'target_learning',
        proficiency_level: targetProficiency,
      });
      await refreshProfile();
      setSuccessMsg('Target learning language added.');
      setTimeout(() => setSuccessMsg(null), 3000);
    } catch (err: any) {
      setErrorMsg(err.message || 'Failed to add language.');
    }
  };

  const handleRemoveLanguage = async (prefId: string) => {
    try {
      await removeUserLanguage(prefId);
      await refreshProfile();
    } catch {
      alert('Unable to remove language preference.');
    }
  };

  return (
    <div className="max-w-4xl mx-auto px-4 py-8 space-y-8">
      {/* Title */}
      <div className="border-b border-navy/15 pb-4">
        <span className="font-mono text-xs uppercase tracking-widest text-primaryRed font-bold">
          ACCOUNT IDENTITY // METADATA
        </span>
        <h1 className="text-3xl font-extrabold text-navy tracking-tight mt-1">
          Learner Profile
        </h1>
        <p className="text-xs text-navy/60 font-mono mt-1">
          Manage your personal details and multilingual learning preferences.
        </p>
      </div>

      {successMsg && (
        <div className="p-3 bg-navy text-cream font-mono text-xs">
          {successMsg}
        </div>
      )}

      {errorMsg && (
        <div className="p-3 bg-primaryRed/10 border border-primaryRed text-primaryRed font-mono text-xs">
          {errorMsg}
        </div>
      )}

      {/* Account Overview Card */}
      <Card variant="default">
        <h2 className="font-mono text-xs uppercase text-navy/70 font-bold mb-4">
          ACCOUNT ATTRIBUTES
        </h2>
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 font-mono text-xs">
          <div>
            <span className="text-navy/50 block">USERNAME</span>
            <span className="font-bold text-navy text-sm">{user?.username}</span>
          </div>
          <div>
            <span className="text-navy/50 block">EMAIL ADDRESS</span>
            <span className="font-bold text-navy text-sm">{user?.email}</span>
          </div>
          <div>
            <span className="text-navy/50 block">SECURITY STATUS</span>
            <Badge variant={user?.is_verified ? 'verified' : 'danger'}>
              {user?.is_verified ? 'EMAIL VERIFIED' : 'PENDING VERIFICATION'}
            </Badge>
          </div>
        </div>
      </Card>

      {/* Profile Edit Form */}
      <Card variant="default">
        <h2 className="font-mono text-xs uppercase text-navy/70 font-bold mb-4">
          PUBLIC BIO & DISPLAY NAME
        </h2>
        <form onSubmit={handleUpdateProfile} className="space-y-4">
          <Input
            label="Display Name"
            value={displayName}
            onChange={(e) => setDisplayName(e.target.value)}
            placeholder="Your public moniker"
          />

          <div>
            <label className="block text-[11px] font-mono uppercase text-navy/70 mb-1">
              Learner Bio
            </label>
            <textarea
              value={bio}
              onChange={(e) => setBio(e.target.value)}
              rows={3}
              placeholder="Tell other learners about your language goals..."
              className="w-full bg-cream border border-navy/30 px-3 py-2 text-xs font-mono focus:outline-none focus:border-navy"
            />
          </div>

          <Button variant="primary" size="sm" type="submit" isLoading={isUpdating}>
            SAVE CHANGES
          </Button>
        </form>
      </Card>

      {/* Language Preferences */}
      <Card variant="default">
        <h2 className="font-mono text-xs uppercase text-navy/70 font-bold mb-4">
          MULTILINGUAL CONFIGURATION
        </h2>

        {/* Native Language */}
        <div className="mb-6 pb-6 border-b border-navy/10">
          <p className="text-xs font-mono text-navy/60 uppercase mb-2">PRIMARY NATIVE LANGUAGE</p>
          <div className="inline-block bg-navy text-cream px-3 py-1 font-devanagari text-sm font-semibold">
            {user?.native_language
              ? `${user.native_language.name} (${user.native_language.native_name})`
              : 'Nepali (नेपाली)'}
          </div>
        </div>

        {/* Target Languages */}
        <div>
          <p className="text-xs font-mono text-navy/60 uppercase mb-3">TARGET STUDY LANGUAGES</p>
          {user?.target_languages && user.target_languages.length > 0 ? (
            <div className="divide-y divide-navy/10 mb-4">
              {user.target_languages.map((tl) => (
                <div key={tl.id} className="py-2.5 flex items-center justify-between font-mono text-xs">
                  <div>
                    <span className="font-bold text-navy">{tl.name}</span>
                    <span className="text-navy/50 ml-2">[{tl.code.toUpperCase()}]</span>
                    <span className="text-primaryRed ml-2 text-[10px]">
                      ({tl.proficiency_level.toUpperCase()})
                    </span>
                  </div>
                  <Button variant="ghost" size="sm" onClick={() => handleRemoveLanguage(tl.id)}>
                    REMOVE
                  </Button>
                </div>
              ))}
            </div>
          ) : (
            <p className="text-xs font-mono text-navy/50 mb-4">No target study languages configured.</p>
          )}

          {/* Add target language form */}
          <div className="flex flex-wrap items-center gap-2 pt-2 border-t border-navy/10">
            <select
              value={targetLangCode}
              onChange={(e) => setTargetLangCode(e.target.value)}
              className="bg-cream border border-navy/30 px-3 py-1.5 text-xs font-mono"
            >
              <option value="en">English (English)</option>
              <option value="ne">Nepali (नेपाली)</option>
            </select>

            <select
              value={targetProficiency}
              onChange={(e) => setTargetProficiency(e.target.value)}
              className="bg-cream border border-navy/30 px-3 py-1.5 text-xs font-mono"
            >
              <option value="beginner">Beginner</option>
              <option value="intermediate">Intermediate</option>
              <option value="advanced">Advanced</option>
            </select>

            <Button variant="secondary" size="sm" onClick={handleAddTargetLanguage}>
              ADD TARGET LANGUAGE
            </Button>
          </div>
        </div>
      </Card>
    </div>
  );
};
