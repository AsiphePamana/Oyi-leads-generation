import React, { useState } from 'react';
import { DashboardLayout } from '../components/layout/DashboardLayout';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '../components/ui/Card';
import { Button } from '../components/ui/Button';
import { useAuth } from '../contexts/AuthContext';
import { Download, Upload, FileText, AlertCircle, CheckCircle, XCircle } from 'lucide-react';

interface ImportResult {
  success: Array<{ email: string; action: string }>;
  failed: Array<{ email: string; reason: string }>;
  skipped: Array<{ email: string; reason: string }>;
  total_processed: number;
}

export const TeamImportExport: React.FC = () => {
  const { user } = useAuth();
  const [importing, setImporting] = useState(false);
  const [exporting, setExporting] = useState(false);
  const [importResult, setImportResult] = useState<ImportResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);

  const handleFileSelect = (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (file) {
      if (!file.name.endsWith('.csv')) {
        setError('Please select a CSV file');
        return;
      }
      setSelectedFile(file);
      setError(null);
    }
  };

  const handleExport = async () => {
    try {
      setExporting(true);
      setError(null);

      const token = localStorage.getItem('access_token') || localStorage.getItem('token');
      
      // Get user's organization
      const orgsResponse = await fetch('http://localhost:8000/api/v1/organizations/', {
        headers: { 'Authorization': `Bearer ${token}` }
      });

      if (!orgsResponse.ok) throw new Error('Failed to fetch organizations');
      
      const orgsData = await orgsResponse.json();
      if (!orgsData.organizations || orgsData.organizations.length === 0) {
        throw new Error('No organization found');
      }

      const orgId = orgsData.organizations[0].id;

      // Export members
      const response = await fetch(
        `http://localhost:8000/api/v1/team/organizations/${orgId}/members/export`,
        {
          headers: { 'Authorization': `Bearer ${token}` }
        }
      );

      if (!response.ok) throw new Error('Export failed');

      // Download file
      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `team_members_${new Date().toISOString().split('T')[0]}.csv`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);

    } catch (err: any) {
      setError(err.message || 'Export failed');
    } finally {
      setExporting(false);
    }
  };

  const handleDownloadTemplate = async () => {
    try {
      const token = localStorage.getItem('access_token') || localStorage.getItem('token');
      
      // Get user's organization
      const orgsResponse = await fetch('http://localhost:8000/api/v1/organizations/', {
        headers: { 'Authorization': `Bearer ${token}` }
      });

      if (!orgsResponse.ok) throw new Error('Failed to fetch organizations');
      
      const orgsData = await orgsResponse.json();
      if (!orgsData.organizations || orgsData.organizations.length === 0) {
        throw new Error('No organization found');
      }

      const orgId = orgsData.organizations[0].id;

      // Download template
      const response = await fetch(
        `http://localhost:8000/api/v1/team/organizations/${orgId}/members/template`,
        {
          headers: { 'Authorization': `Bearer ${token}` }
        }
      );

      if (!response.ok) throw new Error('Download failed');

      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = 'team_members_import_template.csv';
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);

    } catch (err: any) {
      setError(err.message || 'Download failed');
    }
  };

  const handleImport = async () => {
    if (!selectedFile) {
      setError('Please select a file first');
      return;
    }

    try {
      setImporting(true);
      setError(null);
      setImportResult(null);

      const token = localStorage.getItem('access_token') || localStorage.getItem('token');
      
      // Get user's organization
      const orgsResponse = await fetch('http://localhost:8000/api/v1/organizations/', {
        headers: { 'Authorization': `Bearer ${token}` }
      });

      if (!orgsResponse.ok) throw new Error('Failed to fetch organizations');
      
      const orgsData = await orgsResponse.json();
      if (!orgsData.organizations || orgsData.organizations.length === 0) {
        throw new Error('No organization found');
      }

      const orgId = orgsData.organizations[0].id;

      // Upload file
      const formData = new FormData();
      formData.append('file', selectedFile);

      const response = await fetch(
        `http://localhost:8000/api/v1/team/organizations/${orgId}/members/import`,
        {
          method: 'POST',
          headers: { 'Authorization': `Bearer ${token}` },
          body: formData
        }
      );

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Import failed');
      }

      const result = await response.json();
      setImportResult(result.results);
      setSelectedFile(null);

      // Reset file input
      const fileInput = document.getElementById('file-input') as HTMLInputElement;
      if (fileInput) fileInput.value = '';

    } catch (err: any) {
      setError(err.message || 'Import failed');
    } finally {
      setImporting(false);
    }
  };

  return (
    <DashboardLayout>
      <div className="space-y-6">
        {/* Header */}
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Import/Export Team Members</h1>
          <p className="mt-2 text-gray-600">
            Bulk manage your team members using CSV files
          </p>
        </div>

        {/* Error Message */}
        {error && (
          <div className="bg-red-50 border border-red-200 rounded-lg p-4 flex items-start gap-3">
            <AlertCircle className="h-5 w-5 text-red-600 flex-shrink-0 mt-0.5" />
            <div>
              <h3 className="text-sm font-medium text-red-800">Error</h3>
              <p className="text-sm text-red-700 mt-1">{error}</p>
            </div>
          </div>
        )}

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Export Section */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Download className="h-5 w-5" />
                Export Team Members
              </CardTitle>
              <CardDescription>
                Download your current team members as a CSV file
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
                <h4 className="text-sm font-medium text-blue-900 mb-2">Export includes:</h4>
                <ul className="text-sm text-blue-800 space-y-1">
                  <li>• Email addresses</li>
                  <li>• Names and roles</li>
                  <li>• Join dates</li>
                  <li>• Contact information</li>
                </ul>
              </div>

              <Button 
                onClick={handleExport} 
                disabled={exporting}
                className="w-full"
              >
                {exporting ? (
                  <>
                    <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2" />
                    Exporting...
                  </>
                ) : (
                  <>
                    <Download className="h-4 w-4 mr-2" />
                    Export to CSV
                  </>
                )}
              </Button>
            </CardContent>
          </Card>

          {/* Import Section */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Upload className="h-5 w-5" />
                Import Team Members
              </CardTitle>
              <CardDescription>
                Upload a CSV file to bulk invite team members
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="bg-amber-50 border border-amber-200 rounded-lg p-4">
                <h4 className="text-sm font-medium text-amber-900 mb-2">CSV Format:</h4>
                <ul className="text-sm text-amber-800 space-y-1">
                  <li>• Email (required)</li>
                  <li>• First Name (optional)</li>
                  <li>• Last Name (optional)</li>
                  <li>• Role: owner, admin, or member (optional)</li>
                </ul>
              </div>

              <Button 
                onClick={handleDownloadTemplate}
                variant="outline"
                className="w-full"
              >
                <FileText className="h-4 w-4 mr-2" />
                Download Template
              </Button>

              <div className="border-2 border-dashed border-gray-300 rounded-lg p-6 text-center">
                <input
                  id="file-input"
                  type="file"
                  accept=".csv"
                  onChange={handleFileSelect}
                  className="hidden"
                />
                <label
                  htmlFor="file-input"
                  className="cursor-pointer flex flex-col items-center gap-2"
                >
                  <Upload className="h-8 w-8 text-gray-400" />
                  <span className="text-sm text-gray-600">
                    {selectedFile ? selectedFile.name : 'Click to select CSV file'}
                  </span>
                </label>
              </div>

              <Button 
                onClick={handleImport} 
                disabled={importing || !selectedFile}
                className="w-full"
              >
                {importing ? (
                  <>
                    <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2" />
                    Importing...
                  </>
                ) : (
                  <>
                    <Upload className="h-4 w-4 mr-2" />
                    Import Members
                  </>
                )}
              </Button>
            </CardContent>
          </Card>
        </div>

        {/* Import Results */}
        {importResult && (
          <Card>
            <CardHeader>
              <CardTitle>Import Results</CardTitle>
              <CardDescription>
                Processed {importResult.total_processed} rows
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              {/* Success */}
              {importResult.success.length > 0 && (
                <div className="bg-green-50 border border-green-200 rounded-lg p-4">
                  <div className="flex items-center gap-2 mb-3">
                    <CheckCircle className="h-5 w-5 text-green-600" />
                    <h3 className="text-sm font-medium text-green-900">
                      Successfully Processed ({importResult.success.length})
                    </h3>
                  </div>
                  <div className="space-y-2">
                    {importResult.success.map((item, index) => (
                      <div key={index} className="text-sm text-green-800 flex items-center gap-2">
                        <span className="font-medium">{item.email}</span>
                        <span className="text-green-600">- {item.action}</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Skipped */}
              {importResult.skipped.length > 0 && (
                <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4">
                  <div className="flex items-center gap-2 mb-3">
                    <AlertCircle className="h-5 w-5 text-yellow-600" />
                    <h3 className="text-sm font-medium text-yellow-900">
                      Skipped ({importResult.skipped.length})
                    </h3>
                  </div>
                  <div className="space-y-2">
                    {importResult.skipped.map((item, index) => (
                      <div key={index} className="text-sm text-yellow-800 flex items-center gap-2">
                        <span className="font-medium">{item.email}</span>
                        <span className="text-yellow-600">- {item.reason}</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Failed */}
              {importResult.failed.length > 0 && (
                <div className="bg-red-50 border border-red-200 rounded-lg p-4">
                  <div className="flex items-center gap-2 mb-3">
                    <XCircle className="h-5 w-5 text-red-600" />
                    <h3 className="text-sm font-medium text-red-900">
                      Failed ({importResult.failed.length})
                    </h3>
                  </div>
                  <div className="space-y-2">
                    {importResult.failed.map((item, index) => (
                      <div key={index} className="text-sm text-red-800 flex items-center gap-2">
                        <span className="font-medium">{item.email}</span>
                        <span className="text-red-600">- {item.reason}</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </CardContent>
          </Card>
        )}

        {/* Instructions */}
        <Card>
          <CardHeader>
            <CardTitle>How to Use</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              <div>
                <h4 className="text-sm font-medium text-gray-900 mb-2">Exporting:</h4>
                <ol className="text-sm text-gray-600 space-y-1 list-decimal list-inside">
                  <li>Click "Export to CSV" to download your current team members</li>
                  <li>The file will include all member information</li>
                  <li>Use this as a backup or to edit and re-import</li>
                </ol>
              </div>

              <div>
                <h4 className="text-sm font-medium text-gray-900 mb-2">Importing:</h4>
                <ol className="text-sm text-gray-600 space-y-1 list-decimal list-inside">
                  <li>Download the template to see the required format</li>
                  <li>Fill in the email addresses (required) and optional fields</li>
                  <li>Save as CSV and upload using the import button</li>
                  <li>Existing users will be added immediately, new users will receive invitations</li>
                </ol>
              </div>

              <div className="bg-gray-50 border border-gray-200 rounded-lg p-4">
                <h4 className="text-sm font-medium text-gray-900 mb-2">Important Notes:</h4>
                <ul className="text-sm text-gray-600 space-y-1">
                  <li>• Import respects your package's team member limit</li>
                  <li>• Duplicate emails will be skipped</li>
                  <li>• Invalid email addresses will fail</li>
                  <li>• New users will receive invitation emails</li>
                  <li>• Existing users will be added to your organization immediately</li>
                </ul>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>
    </DashboardLayout>
  );
};
