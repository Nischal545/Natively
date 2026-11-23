import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { changePassword, deleteAccount } from '../api/auth';
import { Card } from '../components/ui/Card';
import { Button } from '../components/ui/Button';
import { Input } from '../components/ui/Input';

export const SettingsPage: React.FC = () => {
  const { logout } = useAuth();
  const navigate = useNavigate();

  // Password Change State
  const [oldPassword, setOldPassword] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [pwdLoading, setPwdLoading] = useState(false);
  const [pwdSuccess, setPwdSuccess] = useState<string | null>(null);
  const [pwdError, setPwdError] = useState<string | null>(null);

  // Account Deletion State
  const [deleteConfirmation, setDeleteConfirmation] = useState('');
  const [deleteLoading, setDeleteLoading] = useState(false);
  const [deleteError, setDeleteError] = useState<string | null>(null);

  const handlePasswordChange = async (e: React.FormEvent) => {
    e.preventDefault();
    setPwdLoading(true);
    setPwdSuccess(null);
    setPwdError(null);

    try {
      await changePassword({ old_password: oldPassword, new_password: newPassword });
      setPwdSuccess('Password changed successfully.');
      setOldPassword('');
      setNewPassword('');
    } catch (err: any) {
      setPwdError(err.message || 'Failed to update password.');
    } finally {
      setPwdLoading(false);
    }
  };

  const handleDeleteAccount = async (e: React.FormEvent) => {
    e.preventDefault();
    if (deleteConfirmation !== 'DELETE MY ACCOUNT') {
      setDeleteError('Please type the exact phrase "DELETE MY ACCOUNT" to confirm.');
      return;
    }

    setDeleteLoading(true);
    setDeleteError(null);

    try {
      await deleteAccount({ confirmation: deleteConfirmation });
      alert('Your account deletion request has been submitted with a 30-day grace period.');
      logout();
      navigate('/');
    } catch (err: any) {
      setDeleteError(err.message || 'Account deletion request failed.');
    } finally {
      setDeleteLoading(false);
    }
  };

  return (
    <div className="max-w-4xl mx-auto px-4 py-8 space-y-8">
      {/* Title */}
      <div className="border-b border-navy/15 pb-4">
        <span className="font-mono text-xs uppercase tracking-widest text-primaryRed font-bold">
          SECURITY & PRIVACY // CONFIGURATION
        </span>
        <h1 className="text-3xl font-extrabold text-navy tracking-tight mt-1">
          Account Settings
        </h1>
      </div>

      {/* Change Password Card */}
      <Card variant="default">
        <h2 className="font-mono text-xs uppercase text-navy/70 font-bold mb-4">
          CHANGE PASSWORD
        </h2>

        {pwdSuccess && (
          <div className="p-3 bg-navy text-cream font-mono text-xs mb-4">
            {pwdSuccess}
          </div>
        )}

        {pwdError && (
          <div className="p-3 bg-primaryRed/10 border border-primaryRed text-primaryRed font-mono text-xs mb-4">
            {pwdError}
          </div>
        )}

        <form onSubmit={handlePasswordChange} className="space-y-4 max-w-md">
          <Input
            label="Current Password"
            type="password"
            value={oldPassword}
            onChange={(e) => setOldPassword(e.target.value)}
            required
          />

          <Input
            label="New Password (min 8 characters)"
            type="password"
            value={newPassword}
            onChange={(e) => setNewPassword(e.target.value)}
            required
          />

          <Button variant="primary" size="sm" type="submit" isLoading={pwdLoading}>
            UPDATE PASSWORD
          </Button>
        </form>
      </Card>

      {/* Danger Zone: Account Soft Deletion */}
      <Card variant="default" className="border-2 border-primaryRed/50">
        <div className="mb-4">
          <span className="font-mono text-xs uppercase tracking-widest text-primaryRed font-bold">
            DANGER ZONE // SOFT DELETION
          </span>
          <h2 className="text-xl font-bold text-navy mt-1">
            Request Account Deletion
          </h2>
          <p className="text-xs text-navy/70 leading-relaxed font-sans mt-2">
            Deleting your account will immediately disable login access and initiate a{' '}
            <strong>30-day grace period</strong>. During this window, you may contact support or log in
            to cancel the deletion. After 30 days, all personal identifiers, email records, and login
            credentials are permanently anonymized and wiped in accordance with privacy laws.
          </p>
        </div>

        {deleteError && (
          <div className="p-3 bg-primaryRed/10 border border-primaryRed text-primaryRed font-mono text-xs mb-4">
            {deleteError}
          </div>
        )}

        <form onSubmit={handleDeleteAccount} className="space-y-4 max-w-md pt-2">
          <Input
            label='Type "DELETE MY ACCOUNT" to confirm'
            value={deleteConfirmation}
            onChange={(e) => setDeleteConfirmation(e.target.value)}
            placeholder="DELETE MY ACCOUNT"
            required
          />

          <Button
            variant="danger"
            size="sm"
            type="submit"
            isLoading={deleteLoading}
            disabled={deleteConfirmation !== 'DELETE MY ACCOUNT'}
          >
            CONFIRM SOFT DELETION
          </Button>
        </form>
      </Card>
    </div>
  );
};
