import React from 'react';
import { Loader2 } from 'lucide-react';

interface ProgressBarProps {
  current: number;
  total: number;
  percentage?: number;
  label?: string;
  showPercentage?: boolean;
  showCount?: boolean;
  size?: 'sm' | 'md' | 'lg';
  color?: 'blue' | 'green' | 'purple' | 'orange';
  animated?: boolean;
  className?: string;
}

export const ProgressBar: React.FC<ProgressBarProps> = ({
  current,
  total,
  percentage,
  label,
  showPercentage = true,
  showCount = true,
  size = 'md',
  color = 'blue',
  animated = true,
  className = ''
}) => {
  const calculatedPercentage = percentage ?? (total > 0 ? (current / total) * 100 : 0);
  const roundedPercentage = Math.min(Math.round(calculatedPercentage), 100);

  const sizeClasses = {
    sm: 'h-2',
    md: 'h-3',
    lg: 'h-4'
  };

  const colorClasses = {
    blue: 'bg-blue-600',
    green: 'bg-green-600',
    purple: 'bg-purple-600',
    orange: 'bg-orange-600'
  };

  const lightColorClasses = {
    blue: 'bg-blue-100',
    green: 'bg-green-100',
    purple: 'bg-purple-100',
    orange: 'bg-orange-100'
  };

  return (
    <div className={`w-full ${className}`}>
      {/* Label and Stats */}
      {(label || showCount || showPercentage) && (
        <div className="flex items-center justify-between mb-2">
          <div className="flex items-center gap-2">
            {label && (
              <span className="text-sm font-medium text-gray-700">{label}</span>
            )}
            {animated && roundedPercentage < 100 && (
              <Loader2 className="h-4 w-4 animate-spin text-gray-400" />
            )}
          </div>
          <div className="flex items-center gap-2 text-sm">
            {showCount && (
              <span className="text-gray-600">
                {current.toLocaleString()} / {total.toLocaleString()}
              </span>
            )}
            {showPercentage && (
              <span className="font-semibold text-gray-900">
                {roundedPercentage}%
              </span>
            )}
          </div>
        </div>
      )}

      {/* Progress Bar */}
      <div className={`w-full ${lightColorClasses[color]} rounded-full overflow-hidden ${sizeClasses[size]}`}>
        <div
          className={`${colorClasses[color]} ${sizeClasses[size]} rounded-full transition-all duration-500 ease-out ${
            animated ? 'animate-pulse' : ''
          }`}
          style={{ width: `${roundedPercentage}%` }}
          role="progressbar"
          aria-valuenow={roundedPercentage}
          aria-valuemin={0}
          aria-valuemax={100}
        />
      </div>
    </div>
  );
};

// Compact version for inline use
interface CompactProgressBarProps {
  percentage: number;
  size?: 'xs' | 'sm' | 'md';
  color?: 'blue' | 'green' | 'purple' | 'orange';
  showPercentage?: boolean;
}

export const CompactProgressBar: React.FC<CompactProgressBarProps> = ({
  percentage,
  size = 'sm',
  color = 'blue',
  showPercentage = true
}) => {
  const roundedPercentage = Math.min(Math.round(percentage), 100);

  const sizeClasses = {
    xs: 'h-1',
    sm: 'h-2',
    md: 'h-3'
  };

  const colorClasses = {
    blue: 'bg-blue-600',
    green: 'bg-green-600',
    purple: 'bg-purple-600',
    orange: 'bg-orange-600'
  };

  const lightColorClasses = {
    blue: 'bg-blue-100',
    green: 'bg-green-100',
    purple: 'bg-purple-100',
    orange: 'bg-orange-100'
  };

  return (
    <div className="flex items-center gap-2">
      <div className={`flex-1 ${lightColorClasses[color]} rounded-full overflow-hidden ${sizeClasses[size]}`}>
        <div
          className={`${colorClasses[color]} ${sizeClasses[size]} rounded-full transition-all duration-300`}
          style={{ width: `${roundedPercentage}%` }}
        />
      </div>
      {showPercentage && (
        <span className="text-xs font-medium text-gray-600 min-w-[3rem] text-right">
          {roundedPercentage}%
        </span>
      )}
    </div>
  );
};
