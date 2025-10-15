import React, { useState } from 'react';
import { X, Upload, FileText, AlertCircle, CheckCircle, Download } from 'lucide-react';
import { Button } from './ui/Button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from './ui/Card';
import api from '../lib/api';

interface LeadImportModalProps {
  isOpen: boolean;
  onClose: () => void;
  organizationId: number;
  onImportComplete: () => void;
}

interface ImportSession {
  session_id: string;
  file_info: {
    filename: string;
    file_type: string;
    detected_columns: string[];
  };
  total_records: number;
  valid_records_count: number;
  invalid_records_count: number;
  field_mapping: Record<string, string>;
  preview_records: any[];
  invalid_records: any[];
  status: string;
}

interface ImportStatus {
  session_id: string;
  status: string;
  total_records: number;
  valid_records_count: number;
  imported_count: number;
  failed_count: number;
  progress_percentage: number;
  errors: string[];
}

export const LeadImportModal: React.FC<LeadImportModalProps> = ({
  isOpen,
  onClose,
  organizationId,
  onImportComplete
}) => {
  const [step, setStep] = useState<'upload' | 'preview' | 'importing' | 'complete'>('upload');
  const [file, setFile] = useState<File | null>(null);
  const [dragActive, setDragActive] = useState(false);
  const [session, setSession] = useState<ImportSession | null>(null);
  const [importStatus, setImportStatus] = useState<ImportStatus | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [skipDuplicates, setSkipDuplicates] = useState(true);

  if (!isOpen) return null;

  const handleDrag = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true);
    } else if (e.type === 'dragleave') {
      setDragActive(false);
    }
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);

    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFileSelect(e.dataTransfer.files[0]);
    }
  };

  const handleFileSelect = (selectedFile: File) => {
    const validTypes = [
      'text/csv',
      'application/vnd.ms-excel',
      'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
      'application/pdf'
    ];

    if (!validTypes.includes(selectedFile.type) && 
        !selectedFile.name.match(/\.(csv|xlsx|xls|pdf)$/i)) {
      setError('Invalid file type. Please upload CSV, Excel, or PDF files.');
      return;
    }

    if (selectedFile.size > 10 * 1024 * 1024) {
      setError('File size too large. Maximum size is 10MB.');
      return;
    }

    setFile(selectedFile);
    setError(null);
  };

  const handleFileInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      handleFileSelect(e.target.files[0]);
    }
  };

  const handleUpload = async () => {
    if (!file) return;

    try {
      setError(null);
      const formData = new FormData();
      formData.append('file', file);
      formData.append('organization_id', organizationId.toString());

      const response = await api.post('/import/parse', formData, {
        headers: {
          'Content-Type': 'multipart/form-data'
        }
      });

      setSession(response.data);
      setStep('preview');
    } catch (err: any) {
      console.error('Upload error:', err);
      setError(err.response?.data?.detail || 'Failed to upload file');
    }
  };

  const handleConfirmImport = async () => {
    if (!session) return;

    try {
      setError(null);
      setStep('importing');

      const formData = new FormData();
      formData.append('skip_duplicates', skipDuplicates.toString());

      const response = await api.post(`/import/confirm/${session.session_id}`, formData);

      // Poll for status
      pollImportStatus(session.session_id);
    } catch (err: any) {
      console.error('Import error:', err);
      setError(err.response?.data?.detail || 'Failed to start import');
      setStep('preview');
    }
  };

  const pollImportStatus = async (sessionId: string) => {
    const interval = setInterval(async () => {
      try {
        const response = await api.get(`/import/status/${sessionId}`);
        const status: ImportStatus = response.data;
        setImportStatus(status);

        if (status.status === 'completed' || status.status === 'failed') {
          clearInterval(interval);
          setStep('complete');
          if (status.status === 'completed') {
            onImportComplete();
          }
        }
      } catch (err) {
        console.error('Status poll error:', err);
        clearInterval(interval);
      }
    }, 1000);
  };

  const handleClose = () => {
    setStep('upload');
    setFile(null);
    setSession(null);
    setImportStatus(null);
    setError(null);
    onClose();
  };

  const downloadSampleCSV = () => {
    const sampleData = `first_name,last_name,email,phone,company,job_title,website,linkedin_profile,notes
John,Doe,john.doe@example.com,+1234567890,Example Corp,Marketing Manager,https://example.com,https://linkedin.com/in/johndoe,Interested in our product
Jane,Smith,jane.smith@company.com,+0987654321,Another Company,CEO,https://company.com,https://linkedin.com/in/janesmith,Met at conference`;

    const blob = new Blob([sampleData], { type: 'text/csv' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'sample_leads.csv';
    a.click();
    window.URL.revokeObjectURL(url);
  };

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
      <div className="bg-white rounded-lg shadow-xl max-w-4xl w-full max-h-[90vh] overflow-y-auto">
        {/* Header */}
        <div className="flex items-center justify-between p-6 border-b">
          <h2 className="text-2xl font-bold">Import Leads</h2>
          <button onClick={handleClose} className="text-gray-500 hover:text-gray-700">
            <X className="h-6 w-6" />
          </button>
        </div>

        {/* Content */}
        <div className="p-6">
          {error && (
            <div className="mb-4 p-4 bg-red-50 border border-red-200 rounded-lg flex items-start">
              <AlertCircle className="h-5 w-5 text-red-600 mr-2 flex-shrink-0 mt-0.5" />
              <p className="text-red-800">{error}</p>
            </div>
          )}

          {/* Upload Step */}
          {step === 'upload' && (
            <div className="space-y-6">
              <div className="text-center">
                <p className="text-gray-600 mb-4">
                  Upload a CSV, Excel, or PDF file containing your leads. The file should include columns for
                  first name, last name, and email (required), plus any additional information.
                </p>
                <Button variant="outline" onClick={downloadSampleCSV} className="mb-4">
                  <Download className="h-4 w-4 mr-2" />
                  Download Sample CSV
                </Button>
              </div>

              <div
                className={`border-2 border-dashed rounded-lg p-12 text-center ${
                  dragActive ? 'border-blue-500 bg-blue-50' : 'border-gray-300'
                }`}
                onDragEnter={handleDrag}
                onDragLeave={handleDrag}
                onDragOver={handleDrag}
                onDrop={handleDrop}
              >
                <Upload className="h-12 w-12 mx-auto text-gray-400 mb-4" />
                <p className="text-lg font-medium mb-2">
                  {file ? file.name : 'Drag and drop your file here'}
                </p>
                <p className="text-gray-600 mb-4">or</p>
                <label className="cursor-pointer">
                  <span className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 inline-block">
                    Browse Files
                  </span>
                  <input
                    type="file"
                    className="hidden"
                    accept=".csv,.xlsx,.xls,.pdf"
                    onChange={handleFileInputChange}
                  />
                </label>
                <p className="text-sm text-gray-500 mt-4">
                  Supported formats: CSV, Excel (.xlsx, .xls), PDF (Max 10MB)
                </p>
              </div>

              {file && (
                <div className="flex items-center justify-between p-4 bg-gray-50 rounded-lg">
                  <div className="flex items-center">
                    <FileText className="h-8 w-8 text-blue-600 mr-3" />
                    <div>
                      <p className="font-medium">{file.name}</p>
                      <p className="text-sm text-gray-600">
                        {(file.size / 1024).toFixed(2)} KB
                      </p>
                    </div>
                  </div>
                  <Button onClick={handleUpload}>
                    Upload & Parse
                  </Button>
                </div>
              )}
            </div>
          )}

          {/* Preview Step */}
          {step === 'preview' && session && (
            <div className="space-y-6">
              <Card>
                <CardHeader>
                  <CardTitle>Import Summary</CardTitle>
                  <CardDescription>
                    File: {session.file_info.filename} ({session.file_info.file_type})
                  </CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="grid grid-cols-3 gap-4">
                    <div className="text-center p-4 bg-blue-50 rounded-lg">
                      <p className="text-3xl font-bold text-blue-600">{session.total_records}</p>
                      <p className="text-sm text-gray-600">Total Records</p>
                    </div>
                    <div className="text-center p-4 bg-green-50 rounded-lg">
                      <p className="text-3xl font-bold text-green-600">{session.valid_records_count}</p>
                      <p className="text-sm text-gray-600">Valid Records</p>
                    </div>
                    <div className="text-center p-4 bg-red-50 rounded-lg">
                      <p className="text-3xl font-bold text-red-600">{session.invalid_records_count}</p>
                      <p className="text-sm text-gray-600">Invalid Records</p>
                    </div>
                  </div>
                </CardContent>
              </Card>

              {session.preview_records.length > 0 && (
                <Card>
                  <CardHeader>
                    <CardTitle>Preview (First 5 Records)</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="overflow-x-auto">
                      <table className="min-w-full divide-y divide-gray-200">
                        <thead className="bg-gray-50">
                          <tr>
                            <th className="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">Name</th>
                            <th className="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">Email</th>
                            <th className="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">Company</th>
                            <th className="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">Phone</th>
                          </tr>
                        </thead>
                        <tbody className="bg-white divide-y divide-gray-200">
                          {session.preview_records.map((record, idx) => (
                            <tr key={idx}>
                              <td className="px-4 py-2 text-sm">{record.first_name} {record.last_name}</td>
                              <td className="px-4 py-2 text-sm">{record.email}</td>
                              <td className="px-4 py-2 text-sm">{record.company || '-'}</td>
                              <td className="px-4 py-2 text-sm">{record.phone || '-'}</td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  </CardContent>
                </Card>
              )}

              {session.invalid_records.length > 0 && (
                <Card>
                  <CardHeader>
                    <CardTitle className="text-red-600">Invalid Records</CardTitle>
                    <CardDescription>These records will be skipped during import</CardDescription>
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-2 max-h-60 overflow-y-auto">
                      {session.invalid_records.map((record, idx) => (
                        <div key={idx} className="p-3 bg-red-50 rounded border border-red-200">
                          <p className="font-medium text-sm">Row {record.row}</p>
                          <ul className="list-disc list-inside text-sm text-red-700 mt-1">
                            {record.errors.map((error: string, errIdx: number) => (
                              <li key={errIdx}>{error}</li>
                            ))}
                          </ul>
                        </div>
                      ))}
                    </div>
                  </CardContent>
                </Card>
              )}

              <div className="flex items-center space-x-2">
                <input
                  type="checkbox"
                  id="skipDuplicates"
                  checked={skipDuplicates}
                  onChange={(e) => setSkipDuplicates(e.target.checked)}
                  className="rounded"
                />
                <label htmlFor="skipDuplicates" className="text-sm">
                  Skip duplicate emails (recommended)
                </label>
              </div>

              <div className="flex justify-end space-x-3">
                <Button variant="outline" onClick={() => setStep('upload')}>
                  Cancel
                </Button>
                <Button onClick={handleConfirmImport} disabled={session.valid_records_count === 0}>
                  Import {session.valid_records_count} Leads
                </Button>
              </div>
            </div>
          )}

          {/* Importing Step */}
          {step === 'importing' && importStatus && (
            <div className="space-y-6 text-center">
              <div className="animate-spin rounded-full h-16 w-16 border-b-2 border-blue-600 mx-auto"></div>
              <div>
                <h3 className="text-xl font-semibold mb-2">Importing Leads...</h3>
                <p className="text-gray-600">
                  {importStatus.imported_count + importStatus.failed_count} of {importStatus.valid_records_count} processed
                </p>
              </div>
              <div className="w-full bg-gray-200 rounded-full h-4">
                <div
                  className="bg-blue-600 h-4 rounded-full transition-all duration-300"
                  style={{ width: `${importStatus.progress_percentage}%` }}
                ></div>
              </div>
              <p className="text-sm text-gray-600">{importStatus.progress_percentage.toFixed(0)}% Complete</p>
            </div>
          )}

          {/* Complete Step */}
          {step === 'complete' && importStatus && (
            <div className="space-y-6 text-center">
              {importStatus.status === 'completed' ? (
                <>
                  <CheckCircle className="h-16 w-16 text-green-600 mx-auto" />
                  <div>
                    <h3 className="text-xl font-semibold mb-2">Import Complete!</h3>
                    <p className="text-gray-600">
                      Successfully imported {importStatus.imported_count} leads
                    </p>
                    {importStatus.failed_count > 0 && (
                      <p className="text-red-600 mt-2">
                        {importStatus.failed_count} leads failed to import
                      </p>
                    )}
                  </div>
                </>
              ) : (
                <>
                  <AlertCircle className="h-16 w-16 text-red-600 mx-auto" />
                  <div>
                    <h3 className="text-xl font-semibold mb-2">Import Failed</h3>
                    <p className="text-gray-600">An error occurred during import</p>
                  </div>
                </>
              )}

              {importStatus.errors.length > 0 && (
                <Card>
                  <CardHeader>
                    <CardTitle className="text-red-600">Errors</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-1 max-h-40 overflow-y-auto text-left">
                      {importStatus.errors.slice(0, 10).map((error, idx) => (
                        <p key={idx} className="text-sm text-red-700">• {error}</p>
                      ))}
                      {importStatus.errors.length > 10 && (
                        <p className="text-sm text-gray-600">
                          ... and {importStatus.errors.length - 10} more errors
                        </p>
                      )}
                    </div>
                  </CardContent>
                </Card>
              )}

              <Button onClick={handleClose} className="w-full">
                Close
              </Button>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
