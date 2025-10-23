import React, { useState, useEffect } from 'react';
import { DashboardLayout } from '../components/layout/DashboardLayout';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '../components/ui/Card';
import { Button } from '../components/ui/Button';
import { 
  Mail, User, Bell, Shield, Loader2, Check, AlertCircle, Send, Building2, Eye, EyeOff, Save 
} from 'lucide-react';

export const Settings: React.FC = () => {
  const [activeTab, setActiveTab] = useState<'profile' | 'smtp' | 'notifications' | 'account'>('profile');
  const [loading, setLoading] = useState(false);
  const [saving, setSaving] = useState(false);
  const [testingEmail, setTestingEmail] = useState(false);
  const [message, setMessage] = useState<{ type: 'success' | 'error', text: string } | null>(null);
  const [showPassword, setShowPassword] = useState(false);
  const [passwordChanged, setPasswordChanged] = useState(false);

  // Profile State
  const [profile, setProfile] = useState({
    first_name: '',
    last_name: '',
    email: '',
    company_name: '',
    phone: '',
    timezone: 'UTC'
  });

  // SMTP & IMAP State
  const [smtp, setSmtp] = useState({
    smtp_host: '',
    smtp_port: 587,
    smtp_username: '',
    smtp_password: '',
    smtp_use_tls: true,
    smtp_use_ssl: false,
    email_from_name: '',
    email_from_address: '',
    email_signature: '',
    // IMAP Configuration
    imap_host: '',
    imap_port: 993,
    imap_username: '',
    imap_password: '',
    imap_use_ssl: true
  });
  const [testEmail, setTestEmail] = useState('');

  // Notifications State
  const [notifications, setNotifications] = useState({
    email_notifications: true,
    lead_notifications: true,
    campaign_notifications: true,
    response_notifications: true,
    meeting_notifications: true
  });

  // Account State
  const [account, setAccount] = useState<any>(null);
  
  // Password Change State
  const [passwordData, setPasswordData] = useState({
    current_password: '',
    new_password: '',
    confirm_password: ''
  });

  useEffect(() => {
    fetchSettings();
  }, [activeTab]);

  const fetchSettings = async () => {
    setLoading(true);
    setMessage(null);
    try {
      const token = localStorage.getItem('access_token') || localStorage.getItem('token');
      
      if (!token) {
        setMessage({ type: 'error', text: 'Please log in to access settings' });
        setLoading(false);
        return;
      }
      
      const apiBaseUrl = import.meta.env.VITE_API_URL || 'http://localhost:8000';
      
      if (activeTab === 'profile') {
        const response = await fetch(`${apiBaseUrl}/api/v1/settings/profile`, {
          headers: { 'Authorization': `Bearer ${token}` }
        });
        if (response.ok) {
          const data = await response.json();
          setProfile(data);
        } else if (response.status === 401) {
          setMessage({ type: 'error', text: 'Session expired. Please log in again.' });
        }
      } else if (activeTab === 'smtp') {
        const response = await fetch(`${apiBaseUrl}/api/v1/settings/smtp`, {
          headers: { 'Authorization': `Bearer ${token}` }
        });
        if (response.ok) {
          const data = await response.json();
          setSmtp(data);
          setPasswordChanged(false); // Reset password changed flag
        } else if (response.status === 401) {
          setMessage({ type: 'error', text: 'Session expired. Please log in again.' });
        }
      } else if (activeTab === 'notifications') {
        const response = await fetch(`${apiBaseUrl}/api/v1/settings/notifications`, {
          headers: { 'Authorization': `Bearer ${token}` }
        });
        if (response.ok) {
          const data = await response.json();
          setNotifications(data);
        } else if (response.status === 401) {
          setMessage({ type: 'error', text: 'Session expired. Please log in again.' });
        }
      } else if (activeTab === 'account') {
        const response = await fetch(`${apiBaseUrl}/api/v1/settings/account`, {
          headers: { 'Authorization': `Bearer ${token}` }
        });
        if (response.ok) {
          const data = await response.json();
          setAccount(data);
        } else if (response.status === 401) {
          setMessage({ type: 'error', text: 'Session expired. Please log in again.' });
        }
      }
    } catch (error) {
      console.error('Error fetching settings:', error);
    } finally {
      setLoading(false);
    }
  };

  const saveProfile = async () => {
    setSaving(true);
    setMessage(null);
    try {
      const token = localStorage.getItem('access_token') || localStorage.getItem('token');
      const response = await fetch('http://localhost:8000/api/v1/settings/profile', {
        method: 'PUT',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(profile)
      });

      if (response.ok) {
        setMessage({ type: 'success', text: 'Profile updated successfully!' });
      } else {
        setMessage({ type: 'error', text: 'Failed to update profile' });
      }
    } catch (error) {
      setMessage({ type: 'error', text: 'Error updating profile' });
    } finally {
      setSaving(false);
    }
  };

  const saveSMTP = async () => {
    setSaving(true);
    setMessage(null);
    try {
      const token = localStorage.getItem('access_token') || localStorage.getItem('token');
      const apiBaseUrl = import.meta.env.VITE_API_URL || 'http://localhost:8000';
      
      // Prepare SMTP config - only include password if it was changed
      const smtpConfig: any = { ...smtp };
      if (!passwordChanged && smtp.smtp_password === '********') {
        // Don't send masked password if user didn't change it
        smtpConfig.smtp_password = undefined;
      }
      
      const response = await fetch(`${apiBaseUrl}/api/v1/settings/smtp`, {
        method: 'PUT',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(smtpConfig)
      });

      if (response.ok) {
        const data = await response.json();
        setMessage({ type: 'success', text: data.message || 'SMTP configuration saved successfully!' });
        // Don't refresh - keep the password as entered by user
        // User can refresh page manually if they want to see masked password
        setPasswordChanged(false); // Reset flag so next save won't send password unless changed
      } else if (response.status === 401) {
        setMessage({ type: 'error', text: 'Session expired. Please log in again.' });
      } else {
        const errorData = await response.json();
        setMessage({ type: 'error', text: errorData.detail || 'Failed to save SMTP configuration' });
      }
    } catch (error: any) {
      console.error('Error saving SMTP:', error);
      setMessage({ type: 'error', text: error.message || 'Error saving SMTP configuration' });
    } finally {
      setSaving(false);
    }
  };

  const testSMTPConnection = async () => {
    if (!testEmail) {
      setMessage({ type: 'error', text: 'Please enter a test email address' });
      return;
    }

    // Check if password is masked
    if (smtp.smtp_password === '********') {
      setMessage({ type: 'error', text: 'Please enter your SMTP password to test the connection' });
      return;
    }

    setTestingEmail(true);
    setMessage(null);
    try {
      const apiBaseUrl = import.meta.env.VITE_API_URL || 'http://localhost:8000';
      const response = await fetch(`${apiBaseUrl}/api/v1/settings/smtp/test`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          test_email: testEmail,
          smtp_config: smtp
        })
      });

      const data = await response.json();
      if (response.ok) {
        setMessage({ type: 'success', text: data.message || 'Test email sent successfully!' });
      } else {
        setMessage({ type: 'error', text: data.detail || 'SMTP test failed' });
      }
    } catch (error: any) {
      console.error('Error testing SMTP:', error);
      setMessage({ type: 'error', text: error.message || 'Error testing SMTP connection' });
    } finally {
      setTestingEmail(false);
    }
  };

  const saveNotifications = async () => {
    setSaving(true);
    setMessage(null);
    try {
      const token = localStorage.getItem('access_token') || localStorage.getItem('token');
      const apiBaseUrl = import.meta.env.VITE_API_URL || 'http://localhost:8000';
      const response = await fetch(`${apiBaseUrl}/api/v1/settings/notifications`, {
        method: 'PUT',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(notifications)
      });

      if (response.ok) {
        setMessage({ type: 'success', text: 'Notification preferences saved!' });
      } else if (response.status === 401) {
        setMessage({ type: 'error', text: 'Session expired. Please log in again.' });
      } else {
        const errorData = await response.json();
        setMessage({ type: 'error', text: errorData.detail || 'Failed to save notification preferences' });
      }
    } catch (error: any) {
      console.error('Error saving notifications:', error);
      setMessage({ type: 'error', text: error.message || 'Error saving notification preferences' });
    } finally {
      setSaving(false);
    }
  };

  const changePassword = async () => {
    if (passwordData.new_password !== passwordData.confirm_password) {
      setMessage({ type: 'error', text: 'New passwords do not match' });
      return;
    }

    if (passwordData.new_password.length < 8) {
      setMessage({ type: 'error', text: 'Password must be at least 8 characters long' });
      return;
    }

    setSaving(true);
    setMessage(null);
    try {
      const token = localStorage.getItem('access_token') || localStorage.getItem('token');
      const apiBaseUrl = import.meta.env.VITE_API_URL || 'http://localhost:8000';
      const response = await fetch(`${apiBaseUrl}/api/v1/users/change-password`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          current_password: passwordData.current_password,
          new_password: passwordData.new_password
        })
      });

      if (response.ok) {
        setMessage({ type: 'success', text: 'Password changed successfully!' });
        setPasswordData({ current_password: '', new_password: '', confirm_password: '' });
      } else {
        const data = await response.json();
        setMessage({ type: 'error', text: data.detail || 'Failed to change password' });
      }
    } catch (error) {
      setMessage({ type: 'error', text: 'Error changing password' });
    } finally {
      setSaving(false);
    }
  };

  const tabs = [
    { id: 'profile', label: 'Profile', icon: User },
    { id: 'smtp', label: 'Email Configuration', icon: Mail },
    { id: 'notifications', label: 'Notifications', icon: Bell },
    { id: 'account', label: 'Account', icon: Shield }
  ];

  return (
    <DashboardLayout>
      <div className="space-y-6">
        {/* Header */}
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Settings</h1>
          <p className="text-gray-600 mt-1">Manage your account settings and preferences</p>
        </div>

        {/* Tabs */}
        <div className="border-b border-gray-200">
          <nav className="flex space-x-8">
            {tabs.map((tab) => {
              const Icon = tab.icon;
              return (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab.id as any)}
                  className={`
                    flex items-center gap-2 py-4 px-1 border-b-2 font-medium text-sm transition-colors
                    ${activeTab === tab.id
                      ? 'border-blue-500 text-blue-600'
                      : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                    }
                  `}
                >
                  <Icon className="h-5 w-5" />
                  {tab.label}
                </button>
              );
            })}
          </nav>
        </div>

        {/* Message */}
        {message && (
          <div className={`p-4 rounded-lg flex items-center gap-2 ${
            message.type === 'success' ? 'bg-green-50 text-green-800' : 'bg-red-50 text-red-800'
          }`}>
            {message.type === 'success' ? (
              <Check className="h-5 w-5" />
            ) : (
              <AlertCircle className="h-5 w-5" />
            )}
            {message.text}
          </div>
        )}

        {/* Content */}
        {loading ? (
          <div className="flex items-center justify-center py-12">
            <Loader2 className="h-8 w-8 animate-spin text-blue-600" />
          </div>
        ) : (
          <>
            {/* Profile Tab */}
            {activeTab === 'profile' && (
              <Card>
                <CardHeader>
                  <CardTitle>Profile Information</CardTitle>
                  <CardDescription>Update your personal information</CardDescription>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        First Name
                      </label>
                      <input
                        type="text"
                        value={profile.first_name}
                        onChange={(e) => setProfile({ ...profile, first_name: e.target.value })}
                        className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                      />
                    </div>
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        Last Name
                      </label>
                      <input
                        type="text"
                        value={profile.last_name}
                        onChange={(e) => setProfile({ ...profile, last_name: e.target.value })}
                        className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                      />
                    </div>
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Email
                    </label>
                    <input
                      type="email"
                      value={profile.email}
                      disabled
                      className="w-full px-4 py-2 border border-gray-300 rounded-lg bg-gray-50"
                    />
                    <p className="text-xs text-gray-500 mt-1">Email cannot be changed</p>
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Company Name
                    </label>
                    <input
                      type="text"
                      value={profile.company_name}
                      onChange={(e) => setProfile({ ...profile, company_name: e.target.value })}
                      className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Phone
                    </label>
                    <input
                      type="tel"
                      value={profile.phone}
                      onChange={(e) => setProfile({ ...profile, phone: e.target.value })}
                      className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Timezone
                    </label>
                    <select
                      value={profile.timezone}
                      onChange={(e) => setProfile({ ...profile, timezone: e.target.value })}
                      className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                    >
                      <option value="UTC">UTC</option>
                      <option value="America/New_York">Eastern Time</option>
                      <option value="America/Chicago">Central Time</option>
                      <option value="America/Denver">Mountain Time</option>
                      <option value="America/Los_Angeles">Pacific Time</option>
                      <option value="Europe/London">London</option>
                      <option value="Europe/Paris">Paris</option>
                      <option value="Asia/Tokyo">Tokyo</option>
                      <option value="Africa/Johannesburg">Johannesburg</option>
                    </select>
                  </div>

                  <Button onClick={saveProfile} disabled={saving} className="w-full md:w-auto">
                    {saving ? (
                      <>
                        <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                        Saving...
                      </>
                    ) : (
                      'Save Profile'
                    )}
                  </Button>
                </CardContent>
              </Card>
            )}

            {/* SMTP Tab */}
            {activeTab === 'smtp' && (
              <div className="space-y-6">
                <Card>
                  <CardHeader>
                    <CardTitle>SMTP Configuration</CardTitle>
                    <CardDescription>Configure your email sending settings</CardDescription>
                  </CardHeader>
                  <CardContent className="space-y-4">
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                      <div>
                        <label className="block text-sm font-medium text-gray-700 mb-2">
                          SMTP Host
                        </label>
                        <input
                          type="text"
                          value={smtp.smtp_host}
                          onChange={(e) => setSmtp({ ...smtp, smtp_host: e.target.value })}
                          placeholder="smtp.gmail.com"
                          className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                        />
                      </div>
                      <div>
                        <label className="block text-sm font-medium text-gray-700 mb-2">
                          SMTP Port
                        </label>
                        <input
                          type="number"
                          value={smtp.smtp_port}
                          onChange={(e) => setSmtp({ ...smtp, smtp_port: parseInt(e.target.value) })}
                          className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                        />
                      </div>
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        SMTP Username
                      </label>
                      <input
                        type="text"
                        value={smtp.smtp_username}
                        onChange={(e) => setSmtp({ ...smtp, smtp_username: e.target.value })}
                        placeholder="your-email@gmail.com"
                        className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                      />
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        SMTP Password
                      </label>
                      <div className="relative">
                        <input
                          type={showPassword ? "text" : "password"}
                          value={smtp.smtp_password}
                          onChange={(e) => {
                            setSmtp({ ...smtp, smtp_password: e.target.value });
                            setPasswordChanged(true); // Mark password as changed
                          }}
                          onFocus={(e) => {
                            // Clear masked password on focus
                            if (smtp.smtp_password === '********') {
                              setSmtp({ ...smtp, smtp_password: '' });
                              setPasswordChanged(true);
                            }
                          }}
                          placeholder={smtp.smtp_password === '********' ? 'Password saved - click to change' : 'Enter your SMTP password'}
                          className="w-full px-4 py-2 pr-12 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                          autoComplete="new-password"
                        />
                        <button
                          type="button"
                          onClick={() => setShowPassword(!showPassword)}
                          className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-500 hover:text-gray-700 focus:outline-none"
                        >
                          {showPassword ? (
                            <EyeOff className="h-5 w-5" />
                          ) : (
                            <Eye className="h-5 w-5" />
                          )}
                        </button>
                      </div>
                      <p className="text-xs text-gray-500 mt-1">
                        {smtp.smtp_password === '********' ? (
                          <>
                            <span className="text-green-600 font-medium">✓ Password is saved and secure.</span> You don't need to re-enter it unless you want to change it. Click the field to update.
                          </>
                        ) : (
                          <>
                            For Gmail, use an App Password (not your regular password). This is your SMTP password, not your login password.
                            {smtp.smtp_password && !passwordChanged && (
                              <span className="text-green-600 font-medium"> ✓ Password saved</span>
                            )}
                          </>
                        )}
                      </p>
                    </div>

                    <div className="flex gap-4">
                      <label className="flex items-center gap-2">
                        <input
                          type="checkbox"
                          checked={smtp.smtp_use_tls}
                          onChange={(e) => setSmtp({ ...smtp, smtp_use_tls: e.target.checked })}
                          className="rounded border-gray-300"
                        />
                        <span className="text-sm text-gray-700">Use TLS</span>
                      </label>
                      <label className="flex items-center gap-2">
                        <input
                          type="checkbox"
                          checked={smtp.smtp_use_ssl}
                          onChange={(e) => setSmtp({ ...smtp, smtp_use_ssl: e.target.checked })}
                          className="rounded border-gray-300"
                        />
                        <span className="text-sm text-gray-700">Use SSL</span>
                      </label>
                    </div>

                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                      <div>
                        <label className="block text-sm font-medium text-gray-700 mb-2">
                          From Name
                        </label>
                        <input
                          type="text"
                          value={smtp.email_from_name}
                          onChange={(e) => setSmtp({ ...smtp, email_from_name: e.target.value })}
                          placeholder="Your Name"
                          className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                        />
                      </div>
                      <div>
                        <label className="block text-sm font-medium text-gray-700 mb-2">
                          From Email
                        </label>
                        <input
                          type="email"
                          value={smtp.email_from_address}
                          onChange={(e) => setSmtp({ ...smtp, email_from_address: e.target.value })}
                          placeholder="your-email@gmail.com"
                          className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                        />
                      </div>
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        Email Signature
                      </label>
                      <textarea
                        value={smtp.email_signature}
                        onChange={(e) => setSmtp({ ...smtp, email_signature: e.target.value })}
                        rows={4}
                        placeholder="Best regards,&#10;Your Name&#10;Company Name"
                        className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                      />
                    </div>

                    <Button onClick={saveSMTP} disabled={saving} className="w-full md:w-auto">
                      {saving ? (
                        <>
                          <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                          Saving...
                        </>
                      ) : (
                        'Save SMTP Configuration'
                      )}
                    </Button>
                  </CardContent>
                </Card>

                {/* IMAP Configuration */}
                <Card>
                  <CardHeader>
                    <CardTitle>IMAP Configuration (Email Reply Detection)</CardTitle>
                    <CardDescription>Configure IMAP to automatically detect and process email replies from recipients</CardDescription>
                  </CardHeader>
                  <CardContent className="space-y-4">
                    <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 mb-4">
                      <p className="text-sm text-blue-800">
                        <strong>Why configure IMAP?</strong> This allows the system to automatically check your inbox for replies to campaign emails and trigger AI auto-responses.
                      </p>
                    </div>

                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                      <div>
                        <label className="block text-sm font-medium text-gray-700 mb-2">
                          IMAP Host
                        </label>
                        <input
                          type="text"
                          value={smtp.imap_host}
                          onChange={(e) => setSmtp({ ...smtp, imap_host: e.target.value })}
                          placeholder="imap.gmail.com"
                          className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                        />
                      </div>
                      <div>
                        <label className="block text-sm font-medium text-gray-700 mb-2">
                          IMAP Port
                        </label>
                        <input
                          type="number"
                          value={smtp.imap_port}
                          onChange={(e) => setSmtp({ ...smtp, imap_port: parseInt(e.target.value) })}
                          className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                        />
                      </div>
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        IMAP Username
                      </label>
                      <input
                        type="text"
                        value={smtp.imap_username}
                        onChange={(e) => setSmtp({ ...smtp, imap_username: e.target.value })}
                        placeholder="your-email@gmail.com"
                        className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                      />
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        IMAP Password
                      </label>
                      <div className="relative">
                        <input
                          type={showPassword ? "text" : "password"}
                          value={smtp.imap_password}
                          onChange={(e) => {
                            setSmtp({ ...smtp, imap_password: e.target.value });
                          }}
                          onFocus={(e) => {
                            // Clear masked password on focus
                            if (smtp.imap_password === '********') {
                              setSmtp({ ...smtp, imap_password: '' });
                            }
                          }}
                          placeholder={smtp.imap_password === '********' ? 'Password saved - click to change' : 'Enter your IMAP password'}
                          className="w-full px-4 py-2 pr-12 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                          autoComplete="new-password"
                        />
                        <button
                          type="button"
                          onClick={() => setShowPassword(!showPassword)}
                          className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-500 hover:text-gray-700 focus:outline-none"
                        >
                          {showPassword ? (
                            <EyeOff className="h-5 w-5" />
                          ) : (
                            <Eye className="h-5 w-5" />
                          )}
                        </button>
                      </div>
                      <p className="text-xs text-gray-500 mt-1">
                        For Gmail, use the same App Password as SMTP. For other providers, use your email password or app-specific password.
                      </p>
                    </div>

                    <div className="flex gap-4">
                      <label className="flex items-center gap-2">
                        <input
                          type="checkbox"
                          checked={smtp.imap_use_ssl}
                          onChange={(e) => setSmtp({ ...smtp, imap_use_ssl: e.target.checked })}
                          className="rounded border-gray-300"
                        />
                        <span className="text-sm text-gray-700">Use SSL (Recommended)</span>
                      </label>
                    </div>

                    <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4">
                      <p className="text-sm text-yellow-800">
                        <strong>Note:</strong> You can use the same credentials as SMTP if you're using the same email account. The system will check your inbox every 15 minutes for new replies.
                      </p>
                    </div>

                    <Button onClick={saveSMTP} disabled={saving} className="w-full md:w-auto">
                      {saving ? (
                        <>
                          <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                          Saving...
                        </>
                      ) : (
                        <>
                          <Save className="h-4 w-4 mr-2" />
                          Save IMAP Configuration
                        </>
                      )}
                    </Button>
                  </CardContent>
                </Card>

                {/* Test Email */}
                <Card>
                  <CardHeader>
                    <CardTitle>Test Email Configuration</CardTitle>
                    <CardDescription>Send a test email to verify your SMTP settings</CardDescription>
                  </CardHeader>
                  <CardContent className="space-y-4">
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        Test Email Address
                      </label>
                      <input
                        type="email"
                        value={testEmail}
                        onChange={(e) => setTestEmail(e.target.value)}
                        placeholder="test@example.com"
                        className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                      />
                    </div>
                    <Button 
                      onClick={testSMTPConnection} 
                      disabled={testingEmail}
                      variant="outline"
                    >
                      {testingEmail ? (
                        <>
                          <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                          Sending Test Email...
                        </>
                      ) : (
                        <>
                          <Send className="h-4 w-4 mr-2" />
                          Send Test Email
                        </>
                      )}
                    </Button>
                  </CardContent>
                </Card>
              </div>
            )}

            {/* Notifications Tab */}
            {activeTab === 'notifications' && (
              <Card>
                <CardHeader>
                  <CardTitle>Notification Preferences</CardTitle>
                  <CardDescription>Choose which notifications you want to receive</CardDescription>
                </CardHeader>
                <CardContent className="space-y-4">
                  <label className="flex items-center justify-between p-4 border border-gray-200 rounded-lg hover:bg-gray-50">
                    <div>
                      <p className="font-medium text-gray-900">Email Notifications</p>
                      <p className="text-sm text-gray-600">Receive email notifications</p>
                    </div>
                    <input
                      type="checkbox"
                      checked={notifications.email_notifications}
                      onChange={(e) => setNotifications({ ...notifications, email_notifications: e.target.checked })}
                      className="rounded border-gray-300 h-5 w-5"
                    />
                  </label>

                  <label className="flex items-center justify-between p-4 border border-gray-200 rounded-lg hover:bg-gray-50">
                    <div>
                      <p className="font-medium text-gray-900">Lead Notifications</p>
                      <p className="text-sm text-gray-600">Get notified about new leads</p>
                    </div>
                    <input
                      type="checkbox"
                      checked={notifications.lead_notifications}
                      onChange={(e) => setNotifications({ ...notifications, lead_notifications: e.target.checked })}
                      className="rounded border-gray-300 h-5 w-5"
                    />
                  </label>

                  <label className="flex items-center justify-between p-4 border border-gray-200 rounded-lg hover:bg-gray-50">
                    <div>
                      <p className="font-medium text-gray-900">Campaign Notifications</p>
                      <p className="text-sm text-gray-600">Updates about your email campaigns</p>
                    </div>
                    <input
                      type="checkbox"
                      checked={notifications.campaign_notifications}
                      onChange={(e) => setNotifications({ ...notifications, campaign_notifications: e.target.checked })}
                      className="rounded border-gray-300 h-5 w-5"
                    />
                  </label>

                  <label className="flex items-center justify-between p-4 border border-gray-200 rounded-lg hover:bg-gray-50">
                    <div>
                      <p className="font-medium text-gray-900">Response Notifications</p>
                      <p className="text-sm text-gray-600">Get notified when leads respond</p>
                    </div>
                    <input
                      type="checkbox"
                      checked={notifications.response_notifications}
                      onChange={(e) => setNotifications({ ...notifications, response_notifications: e.target.checked })}
                      className="rounded border-gray-300 h-5 w-5"
                    />
                  </label>

                  <label className="flex items-center justify-between p-4 border border-gray-200 rounded-lg hover:bg-gray-50">
                    <div>
                      <p className="font-medium text-gray-900">Meeting Notifications</p>
                      <p className="text-sm text-gray-600">Reminders about scheduled meetings</p>
                    </div>
                    <input
                      type="checkbox"
                      checked={notifications.meeting_notifications}
                      onChange={(e) => setNotifications({ ...notifications, meeting_notifications: e.target.checked })}
                      className="rounded border-gray-300 h-5 w-5"
                    />
                  </label>

                  <Button onClick={saveNotifications} disabled={saving} className="w-full md:w-auto">
                    {saving ? (
                      <>
                        <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                        Saving...
                      </>
                    ) : (
                      'Save Preferences'
                    )}
                  </Button>
                </CardContent>
              </Card>
            )}

            {/* Account Tab */}
            {activeTab === 'account' && (
              <div className="space-y-6">
                {!account ? (
                  <Card>
                    <CardContent className="py-12 text-center">
                      <AlertCircle className="h-12 w-12 text-gray-400 mx-auto mb-4" />
                      <p className="text-gray-600">Unable to load account information</p>
                      <Button 
                        onClick={fetchSettings} 
                        variant="outline" 
                        className="mt-4"
                      >
                        Retry
                      </Button>
                    </CardContent>
                  </Card>
                ) : (
                  <Card>
                    <CardHeader>
                      <CardTitle>Account Information</CardTitle>
                      <CardDescription>View your account details and usage</CardDescription>
                    </CardHeader>
                    <CardContent className="space-y-4">
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                      <div>
                        <p className="text-sm text-gray-600">User ID</p>
                        <p className="font-medium">{account.user_id}</p>
                      </div>
                      <div>
                        <p className="text-sm text-gray-600">Email</p>
                        <p className="font-medium">{account.email}</p>
                      </div>
                      <div>
                        <p className="text-sm text-gray-600">Role</p>
                        <p className="font-medium capitalize">{account.role.replace('_', ' ')}</p>
                      </div>
                      <div>
                        <p className="text-sm text-gray-600">Account Status</p>
                        <p className="font-medium">{account.is_verified ? '✅ Verified' : '⏳ Pending'}</p>
                      </div>
                    </div>

                    {account.organization && (
                      <div className="pt-4 border-t">
                        <div className="flex items-center justify-between mb-3">
                          <h3 className="font-semibold">Current Organization</h3>
                          <Button 
                            variant="outline" 
                            size="sm"
                            onClick={() => window.location.href = '/organizations'}
                          >
                            View All Organizations
                          </Button>
                        </div>
                        <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 mb-4">
                          <div className="flex items-center gap-3">
                            <Building2 className="h-8 w-8 text-blue-600" />
                            <div className="flex-1">
                              <p className="font-semibold text-lg text-gray-900">{account.organization.name}</p>
                              <p className="text-sm text-gray-600">
                                Package: <span className="font-medium text-blue-600">{account.organization.package_name}</span>
                              </p>
                            </div>
                            <span className="px-3 py-1 bg-green-100 text-green-800 text-xs font-semibold rounded-full">
                              Active
                            </span>
                          </div>
                        </div>
                        <p className="text-xs text-gray-500 mt-2">
                          💡 Tip: If you belong to multiple organizations, you can switch between them on the Organizations page.
                        </p>
                      </div>
                    )}

                    {account.quotas && (
                      <div className="pt-4 border-t">
                        <h3 className="font-semibold mb-3">Usage & Quotas</h3>
                        <div className="space-y-3">
                          <div>
                            <div className="flex justify-between text-sm mb-1">
                              <span>Lead Generation</span>
                              <span>{account.quotas.lead_generation_used} / {account.quotas.lead_generation_limit}</span>
                            </div>
                            <div className="w-full bg-gray-200 rounded-full h-2">
                              <div 
                                className="bg-blue-600 h-2 rounded-full"
                                style={{ width: `${(account.quotas.lead_generation_used / account.quotas.lead_generation_limit) * 100}%` }}
                              />
                            </div>
                          </div>
                          <div>
                            <div className="flex justify-between text-sm mb-1">
                              <span>Email Sending</span>
                              <span>{account.quotas.email_sending_used} / {account.quotas.email_sending_limit}</span>
                            </div>
                            <div className="w-full bg-gray-200 rounded-full h-2">
                              <div 
                                className="bg-green-600 h-2 rounded-full"
                                style={{ width: `${(account.quotas.email_sending_used / account.quotas.email_sending_limit) * 100}%` }}
                              />
                            </div>
                          </div>
                        </div>
                      </div>
                    )}
                  </CardContent>
                </Card>
                )}

                {/* Password Change Card */}
                <Card>
                  <CardHeader>
                    <CardTitle>Change Password</CardTitle>
                    <CardDescription>Update your account password</CardDescription>
                  </CardHeader>
                  <CardContent className="space-y-4">
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        Current Password
                      </label>
                      <input
                        type="password"
                        value={passwordData.current_password}
                        onChange={(e) => setPasswordData({ ...passwordData, current_password: e.target.value })}
                        placeholder="Enter current password"
                        className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                      />
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        New Password
                      </label>
                      <input
                        type="password"
                        value={passwordData.new_password}
                        onChange={(e) => setPasswordData({ ...passwordData, new_password: e.target.value })}
                        placeholder="Enter new password (min 8 characters)"
                        className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                      />
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        Confirm New Password
                      </label>
                      <input
                        type="password"
                        value={passwordData.confirm_password}
                        onChange={(e) => setPasswordData({ ...passwordData, confirm_password: e.target.value })}
                        placeholder="Confirm new password"
                        className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                      />
                    </div>

                    <Button 
                      onClick={changePassword} 
                      disabled={saving || !passwordData.current_password || !passwordData.new_password || !passwordData.confirm_password}
                      className="w-full md:w-auto"
                    >
                      {saving ? (
                        <>
                          <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                          Changing Password...
                        </>
                      ) : (
                        'Change Password'
                      )}
                    </Button>
                  </CardContent>
                </Card>
              </div>
            )}
          </>
        )}
      </div>
    </DashboardLayout>
  );
};
