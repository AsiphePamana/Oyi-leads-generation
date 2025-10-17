import React from 'react';
import { DashboardLayout } from '../components/layout/DashboardLayout';
import { APIUsageDashboard } from '../components/super-admin/APIUsageDashboard';

export const APIUsageMonitoring: React.FC = () => {
  return (
    <DashboardLayout>
      <div className="p-8">
        <div className="mb-6">
          <h1 className="text-3xl font-bold text-gray-900">API Usage Monitoring</h1>
          <p className="text-gray-600 mt-1">Monitor and manage API usage across all providers</p>
        </div>
        <APIUsageDashboard />
      </div>
    </DashboardLayout>
  );
};
