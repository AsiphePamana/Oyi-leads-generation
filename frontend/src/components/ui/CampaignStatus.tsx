import React from 'react';
import { 
  PlayCircle, 
  PauseCircle, 
  CheckCircle, 
  XCircle, 
  Clock, 
  FileText,
  Loader2 
} from 'lucide-react';

export type CampaignStatusType = 
  | 'draft' 
  | 'scheduled' 
  | 'running' 
  | 'sending'
  | 'paused' 
  | 'completed' 
  | 'cancelled';

interface CampaignStatusBadgeProps {
  status: CampaignStatusType;
  size?: 'sm' | 'md' | 'lg';
  showIcon?: boolean;
  animated?: boolean;
  className?: string;
}

export const CampaignStatusBadge: React.FC<CampaignStatusBadgeProps> = ({
  status,
  size = 'md',
  showIcon = true,
  animated = true,
  className = ''
}) => {
  const statusConfig: Record<CampaignStatusType, {
    label: string;
    icon: React.ReactNode;
    bgColor: string;
    textColor: string;
    borderColor: string;
  }> = {
    draft: {
      label: 'Draft',
      icon: <FileText className="h-4 w-4" />,
      bgColor: 'bg-gray-50',
      textColor: 'text-gray-700',
      borderColor: 'border-gray-200'
    },
    scheduled: {
      label: 'Scheduled',
      icon: <Clock className="h-4 w-4" />,
      bgColor: 'bg-blue-50',
      textColor: 'text-blue-700',
      borderColor: 'border-blue-200'
    },
    running: {
      label: 'Running',
      icon: animated ? <Loader2 className="h-4 w-4 animate-spin" /> : <PlayCircle className="h-4 w-4" />,
      bgColor: 'bg-green-50',
      textColor: 'text-green-700',
      borderColor: 'border-green-200'
    },
    sending: {
      label: 'Sending',
      icon: <Loader2 className="h-4 w-4 animate-spin" />,
      bgColor: 'bg-green-50',
      textColor: 'text-green-700',
      borderColor: 'border-green-200'
    },
    paused: {
      label: 'Paused',
      icon: <PauseCircle className="h-4 w-4" />,
      bgColor: 'bg-yellow-50',
      textColor: 'text-yellow-700',
      borderColor: 'border-yellow-200'
    },
    completed: {
      label: 'Completed',
      icon: <CheckCircle className="h-4 w-4" />,
      bgColor: 'bg-purple-50',
      textColor: 'text-purple-700',
      borderColor: 'border-purple-200'
    },
    cancelled: {
      label: 'Cancelled',
      icon: <XCircle className="h-4 w-4" />,
      bgColor: 'bg-red-50',
      textColor: 'text-red-700',
      borderColor: 'border-red-200'
    }
  };

  const config = statusConfig[status] || statusConfig.draft;

  const sizeClasses = {
    sm: 'text-xs px-2 py-1',
    md: 'text-sm px-3 py-1.5',
    lg: 'text-base px-4 py-2'
  };

  return (
    <span
      className={`
        inline-flex items-center gap-1.5 rounded-full border font-medium
        ${config.bgColor} ${config.textColor} ${config.borderColor}
        ${sizeClasses[size]}
        ${className}
      `}
    >
      {showIcon && config.icon}
      {config.label}
    </span>
  );
};

// Inline status indicator (smaller, for tables)
interface InlineStatusProps {
  status: CampaignStatusType;
  showLabel?: boolean;
}

export const InlineStatus: React.FC<InlineStatusProps> = ({ 
  status, 
  showLabel = false 
}) => {
  const statusConfig: Record<CampaignStatusType, {
    color: string;
    label: string;
  }> = {
    draft: { color: 'bg-gray-400', label: 'Draft' },
    scheduled: { color: 'bg-blue-500', label: 'Scheduled' },
    running: { color: 'bg-green-500 animate-pulse', label: 'Running' },
    sending: { color: 'bg-green-500 animate-pulse', label: 'Sending' },
    paused: { color: 'bg-yellow-500', label: 'Paused' },
    completed: { color: 'bg-purple-500', label: 'Completed' },
    cancelled: { color: 'bg-red-500', label: 'Cancelled' }
  };

  const config = statusConfig[status] || statusConfig.draft;

  return (
    <div className="flex items-center gap-2">
      <span className={`h-2.5 w-2.5 rounded-full ${config.color}`} />
      {showLabel && (
        <span className="text-sm text-gray-700">{config.label}</span>
      )}
    </div>
  );
};
