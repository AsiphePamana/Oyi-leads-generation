import React, { useState } from 'react';
import { Sparkles, Loader2, RefreshCw, Copy, Check } from 'lucide-react';
import { Button } from './ui/Button';
import { API_URL } from '../lib/api';

interface AIEmailGeneratorProps {
  leadId: number;
  onGenerated: (subject: string, body: string) => void;
  companyInfo?: string;
}

export const AIEmailGenerator: React.FC<AIEmailGeneratorProps> = ({
  leadId,
  onGenerated,
  companyInfo
}) => {
  const [generating, setGenerating] = useState(false);
  const [tone, setTone] = useState('professional');
  const [purpose, setPurpose] = useState('cold_outreach');
  const [keyPoints, setKeyPoints] = useState('');
  const [generatedEmail, setGeneratedEmail] = useState<{subject: string; body: string} | null>(null);
  const [copied, setCopied] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const toneOptions = [
    { value: 'professional', label: 'Professional', emoji: '' },
    { value: 'casual', label: 'Casual', emoji: '' },
    { value: 'friendly', label: 'Friendly', emoji: '' }
  ];

  const purposeOptions = [
    { value: 'cold_outreach', label: 'Cold Outreach' },
    { value: 'follow_up', label: 'Follow-up' },
    { value: 'meeting_request', label: 'Meeting Request' },
    { value: 'introduction', label: 'Introduction' }
  ];

  const handleGenerate = async () => {
    setGenerating(true);
    setError(null);

    try {
      const token = localStorage.getItem('access_token') || localStorage.getItem('token');
      const response = await fetch(`${API_URL}/ai/generate-email`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify({
          lead_id: leadId,
          tone,
          purpose,
          key_points: keyPoints ? keyPoints.split('\n').filter(p => p.trim()) : [],
          company_info: companyInfo
        })
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to generate email');
      }

      const data = await response.json();
      setGeneratedEmail({
        subject: data.subject,
        body: data.body
      });
    } catch (err: any) {
      setError(err.message || 'Failed to generate email');
      console.error('Error generating email:', err);
    } finally {
      setGenerating(false);
    }
  };

  const handleUseEmail = () => {
    if (generatedEmail) {
      onGenerated(generatedEmail.subject, generatedEmail.body);
    }
  };

  const handleCopy = () => {
    if (generatedEmail) {
      navigator.clipboard.writeText(`Subject: ${generatedEmail.subject}\n\n${generatedEmail.body}`);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    }
  };

  return (
    <div className="space-y-4">
      {/* Header */}
      <div className="flex items-center gap-2">
        <Sparkles className="h-5 w-5 text-purple-600" />
        <h3 className="text-lg font-semibold text-gray-900">AI Email Generator</h3>
      </div>

      {/* Configuration */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {/* Tone Selection */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Tone
          </label>
          <div className="grid grid-cols-3 gap-2">
            {toneOptions.map((option) => (
              <button
                key={option.value}
                onClick={() => setTone(option.value)}
                className={`p-3 rounded-lg border-2 transition-all ${
                  tone === option.value
                    ? 'border-purple-600 bg-purple-50'
                    : 'border-gray-200 hover:border-gray-300'
                }`}
              >
                <div className="text-2xl mb-1">{option.emoji}</div>
                <div className="text-xs font-medium">{option.label}</div>
              </button>
            ))}
          </div>
        </div>

        {/* Purpose Selection */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Purpose
          </label>
          <select
            value={purpose}
            onChange={(e) => setPurpose(e.target.value)}
            className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"
          >
            {purposeOptions.map((option) => (
              <option key={option.value} value={option.value}>
                {option.label}
              </option>
            ))}
          </select>
        </div>
      </div>

      {/* Key Points */}
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-2">
          Key Points (Optional)
        </label>
        <textarea
          value={keyPoints}
          onChange={(e) => setKeyPoints(e.target.value)}
          placeholder="Enter key points to include (one per line)&#10;- Your product/service benefits&#10;- Specific value proposition&#10;- Call to action"
          rows={4}
          className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"
        />
      </div>

      {/* Generate Button */}
      <Button
        onClick={handleGenerate}
        disabled={generating}
        className="w-full bg-gradient-to-r from-purple-600 to-indigo-600 hover:from-purple-700 hover:to-indigo-700"
      >
        {generating ? (
          <>
            <Loader2 className="h-4 w-4 mr-2 animate-spin" />
            Generating with AI...
          </>
        ) : (
          <>
            <Sparkles className="h-4 w-4 mr-2" />
            Generate Email
          </>
        )}
      </Button>

      {/* Error Message */}
      {error && (
        <div className="p-4 bg-red-50 border border-red-200 rounded-lg">
          <p className="text-sm text-red-600">{error}</p>
          <p className="text-xs text-red-500 mt-1">
            Make sure OpenAI API key is configured in backend settings.
          </p>
        </div>
      )}

      {/* Generated Email */}
      {generatedEmail && (
        <div className="space-y-4 p-4 bg-gradient-to-br from-purple-50 to-indigo-50 rounded-lg border border-purple-200">
          <div className="flex items-center justify-between">
            <h4 className="font-semibold text-gray-900 flex items-center gap-2">
              <Sparkles className="h-4 w-4 text-purple-600" />
              Generated Email
            </h4>
            <div className="flex gap-2">
              <Button
                variant="outline"
                size="sm"
                onClick={handleCopy}
              >
                {copied ? (
                  <>
                    <Check className="h-4 w-4 mr-1" />
                    Copied!
                  </>
                ) : (
                  <>
                    <Copy className="h-4 w-4 mr-1" />
                    Copy
                  </>
                )}
              </Button>
              <Button
                variant="outline"
                size="sm"
                onClick={handleGenerate}
              >
                <RefreshCw className="h-4 w-4 mr-1" />
                Regenerate
              </Button>
            </div>
          </div>

          {/* Subject */}
          <div>
            <label className="block text-xs font-medium text-gray-600 mb-1">
              Subject Line
            </label>
            <div className="p-3 bg-white rounded-lg border border-purple-200">
              <p className="text-sm font-medium text-gray-900">{generatedEmail.subject}</p>
            </div>
          </div>

          {/* Body */}
          <div>
            <label className="block text-xs font-medium text-gray-600 mb-1">
              Email Body
            </label>
            <div className="p-3 bg-white rounded-lg border border-purple-200 max-h-64 overflow-y-auto">
              <pre className="text-sm text-gray-900 whitespace-pre-wrap font-sans">
                {generatedEmail.body}
              </pre>
            </div>
          </div>

          {/* Use Email Button */}
          <Button
            onClick={handleUseEmail}
            className="w-full bg-purple-600 hover:bg-purple-700"
          >
            Use This Email
          </Button>
        </div>
      )}

      {/* Info Box */}
      <div className="p-3 bg-blue-50 border border-blue-200 rounded-lg">
        <p className="text-xs text-blue-800">
          <strong> Tip:</strong> The AI will personalize the email based on the lead's information
          (name, company, job title, etc.). You can always edit the generated content before sending.
        </p>
      </div>
    </div>
  );
};
