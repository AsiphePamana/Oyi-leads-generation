import React, { useState, useEffect } from 'react';
import { ProgressBar } from './ui/ProgressBar';
import { CampaignStatusBadge } from './ui/CampaignStatus';
import { Mail, MousePointer, Eye, AlertCircle } from 'lucide-react';

interface CampaignProgressProps {
  campaignId: number;
  campaignName: string;
  status: string;
  totalRecipients: number;
  emailsSent: number;
  emailsOpened?: number;
  emailsClicked?: number;
  emailsBounced?: number;
  openRate?: number;
  clickRate?: number;
  realTimeUpdate?: {
    sent: number;
    total: number;
    percentage: number;
  };
}

export const CampaignProgress: React.FC<CampaignProgressProps> = ({
  campaignId,
  campaignName,
  status,
  totalRecipients,
  emailsSent: initialSent,
  emailsOpened = 0,
  emailsClicked = 0,
  emailsBounced = 0,
  openRate = 0,
  clickRate = 0,
  realTimeUpdate
}) => {
  const [emailsSent, setEmailsSent] = useState(initialSent);
  const [percentage, setPercentage] = useState(
    totalRecipients > 0 ? (initialSent / totalRecipients) * 100 : 0
  );

  // Update local state when real-time update arrives
  useEffect(() => {
    if (realTimeUpdate) {
      setEmailsSent(realTimeUpdate.sent);
      setPercentage(realTimeUpdate.percentage);
    }
  }, [realTimeUpdate]);

  const isActive = status === 'running' || status === 'sending';

  return (
    <div className="bg-white rounded-lg border border-gray-200 p-6 shadow-sm hover:shadow-md transition-shadow">
      {/* Header */}
      <div className="flex items-start justify-between mb-4">
        <div>
          <h3 className="text-lg font-semibold text-gray-900 mb-1">
            {campaignName}
          </h3>
          <p className="text-sm text-gray-500">Campaign ID: {campaignId}</p>
        </div>
        <CampaignStatusBadge status={status as any} animated={isActive} />
      </div>

      {/* Progress Bar - Only show for running campaigns */}
      {isActive && (
        <div className="mb-6">
          <ProgressBar
            current={emailsSent}
            total={totalRecipients}
            percentage={percentage}
            label="Sending Progress"
            color={percentage < 100 ? 'blue' : 'green'}
            animated={isActive}
          />
        </div>
      )}

      {/* Stats Grid */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        {/* Sent */}
        <div className="flex items-start gap-3">
          <div className="p-2 bg-blue-50 rounded-lg">
            <Mail className="h-5 w-5 text-blue-600" />
          </div>
          <div>
            <p className="text-2xl font-bold text-gray-900">{emailsSent}</p>
            <p className="text-xs text-gray-500">Sent</p>
          </div>
        </div>

        {/* Opened */}
        <div className="flex items-start gap-3">
          <div className="p-2 bg-green-50 rounded-lg">
            <Eye className="h-5 w-5 text-green-600" />
          </div>
          <div>
            <p className="text-2xl font-bold text-gray-900">{emailsOpened}</p>
            <p className="text-xs text-gray-500">
              Opened {openRate > 0 && `(${openRate.toFixed(1)}%)`}
            </p>
          </div>
        </div>

        {/* Clicked */}
        <div className="flex items-start gap-3">
          <div className="p-2 bg-purple-50 rounded-lg">
            <MousePointer className="h-5 w-5 text-purple-600" />
          </div>
          <div>
            <p className="text-2xl font-bold text-gray-900">{emailsClicked}</p>
            <p className="text-xs text-gray-500">
              Clicked {clickRate > 0 && `(${clickRate.toFixed(1)}%)`}
            </p>
          </div>
        </div>

        {/* Bounced */}
        {emailsBounced > 0 && (
          <div className="flex items-start gap-3">
            <div className="p-2 bg-red-50 rounded-lg">
              <AlertCircle className="h-5 w-5 text-red-600" />
            </div>
            <div>
              <p className="text-2xl font-bold text-gray-900">{emailsBounced}</p>
              <p className="text-xs text-gray-500">Bounced</p>
            </div>
          </div>
        )}
      </div>

      {/* Real-time indicator */}
      {isActive && realTimeUpdate && (
        <div className="mt-4 pt-4 border-t border-gray-100">
          <p className="text-xs text-gray-500 flex items-center gap-1">
            <span className="relative flex h-2 w-2">
              <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-green-400 opacity-75"></span>
              <span className="relative inline-flex rounded-full h-2 w-2 bg-green-500"></span>
            </span>
            Live updates active
          </p>
        </div>
      )}
    </div>
  );
};

// Compact version for campaign list
interface CompactCampaignProgressProps {
  emailsSent: number;
  totalRecipients: number;
  status: string;
  realTimeUpdate?: {
    sent: number;
    total: number;
    percentage: number;
  };
}

export const CompactCampaignProgress: React.FC<CompactCampaignProgressProps> = ({
  emailsSent: initialSent,
  totalRecipients,
  status,
  realTimeUpdate
}) => {
  const [emailsSent, setEmailsSent] = useState(initialSent);
  const [percentage, setPercentage] = useState(
    totalRecipients > 0 ? (initialSent / totalRecipients) * 100 : 0
  );

  useEffect(() => {
    if (realTimeUpdate) {
      setEmailsSent(realTimeUpdate.sent);
      setPercentage(realTimeUpdate.percentage);
    }
  }, [realTimeUpdate]);

  const isActive = status === 'running' || status === 'sending';

  if (!isActive && percentage === 100) {
    return (
      <div className="text-sm text-gray-600">
        {emailsSent} / {totalRecipients} sent
      </div>
    );
  }

  return (
    <div className="space-y-1">
      <div className="flex items-center justify-between text-xs text-gray-600">
        <span>{emailsSent} / {totalRecipients}</span>
        <span className="font-medium">{Math.round(percentage)}%</span>
      </div>
      <div className="w-full bg-gray-100 rounded-full h-2 overflow-hidden">
        <div
          className={`h-2 rounded-full transition-all duration-500 ${
            isActive ? 'bg-green-600 animate-pulse' : 'bg-blue-600'
          }`}
          style={{ width: `${percentage}%` }}
        />
      </div>
    </div>
  );
};
