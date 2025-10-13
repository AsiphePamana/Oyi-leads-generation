import React, { useState, useCallback, useRef } from 'react';

const ImportLeads = ({ organizations = [], onImportComplete, onCancel }) => {
  const [currentStep, setCurrentStep] = useState(1); // 1: Upload, 2: Preview, 3: Configure, 4: Progress
  const [dragActive, setDragActive] = useState(false);
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [sessionId, setSessionId] = useState(null);
  const [parseResult, setParseResult] = useState(null);
  const [importConfig, setImportConfig] = useState({
    organization_id: '',
    source_id: '',
    default_status: 'new',
    default_priority: 'medium',
    skip_duplicates: true
  });
  const [importProgress, setImportProgress] = useState(null);
  const fileInputRef = useRef(null);

  // Supported file types
  const supportedTypes = {
    'text/csv': 'CSV',
    'application/vnd.ms-excel': 'Excel',
    'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet': 'Excel',
    'application/pdf': 'PDF'
  };

  const maxFileSize = 10 * 1024 * 1024; // 10MB

  // Set default organization
  React.useEffect(() => {
    if (organizations.length > 0 && !importConfig.organization_id) {
      setImportConfig(prev => ({
        ...prev,
        organization_id: organizations[0].id
      }));
    }
  }, [organizations]);

  const validateFile = (file) => {
    if (!file) return "No file selected";
    
    if (file.size > maxFileSize) {
      return "File size too large. Maximum size is 10MB.";
    }
    
    if (!supportedTypes[file.type] && !file.name.match(/\.(csv|xlsx?|pdf)$/i)) {
      return "Unsupported file format. Please upload CSV, Excel (.xlsx/.xls), or PDF files.";
    }
    
    return null;
  };

  const handleDrag = useCallback((e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === "dragenter" || e.type === "dragover") {
      setDragActive(true);
    } else if (e.type === "dragleave") {
      setDragActive(false);
    }
  }, []);

  const handleDrop = useCallback((e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFileSelect(e.dataTransfer.files[0]);
    }
  }, []);

  const handleFileSelect = (selectedFile) => {
    const validationError = validateFile(selectedFile);
    if (validationError) {
      setError(validationError);
      return;
    }
    
    setFile(selectedFile);
    setError('');
  };

  const handleFileInputChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      handleFileSelect(e.target.files[0]);
    }
  };

  const parseFile = async () => {
    if (!file || !importConfig.organization_id) {
      setError('Please select a file and organization');
      return;
    }

    setLoading(true);
    setError('');

    try {
      const formData = new FormData();
      formData.append('file', file);
      formData.append('organization_id', importConfig.organization_id);

      const token = localStorage.getItem('token');
      const response = await fetch('http://localhost:8000/api/v1/import/parse', {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`
        },
        body: formData
      });

      if (response.ok) {
        const result = await response.json();
        setParseResult(result);
        setSessionId(result.session_id);
        setCurrentStep(2);
      } else {
        const errorData = await response.json();
        setError(errorData.detail || 'Failed to parse file');
      }
    } catch (err) {
      setError('Network error. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const startImport = async () => {
    if (!sessionId) return;

    setLoading(true);
    setError('');

    try {
      const formData = new FormData();
      if (importConfig.source_id) formData.append('source_id', importConfig.source_id);
      formData.append('default_status', importConfig.default_status);
      formData.append('default_priority', importConfig.default_priority);
      formData.append('skip_duplicates', importConfig.skip_duplicates);

      const token = localStorage.getItem('token');
      const response = await fetch(`http://localhost:8000/api/v1/import/confirm/${sessionId}`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`
        },
        body: formData
      });

      if (response.ok) {
        setCurrentStep(4);
        pollImportStatus();
      } else {
        const errorData = await response.json();
        setError(errorData.detail || 'Failed to start import');
      }
    } catch (err) {
      setError('Network error. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const pollImportStatus = async () => {
    if (!sessionId) return;

    try {
      const token = localStorage.getItem('token');
      const response = await fetch(`http://localhost:8000/api/v1/import/status/${sessionId}`, {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      });

      if (response.ok) {
        const status = await response.json();
        setImportProgress(status);

        if (status.status === 'importing') {
          // Continue polling
          setTimeout(pollImportStatus, 2000);
        } else if (status.status === 'completed') {
          // Import completed
          setTimeout(() => {
            onImportComplete && onImportComplete(status);
          }, 2000);
        } else if (status.status === 'failed') {
          setError('Import failed: ' + (status.errors.join(', ') || 'Unknown error'));
        }
      }
    } catch (err) {
      console.error('Error polling import status:', err);
    }
  };

  const resetImport = () => {
    setCurrentStep(1);
    setFile(null);
    setParseResult(null);
    setSessionId(null);
    setImportProgress(null);
    setError('');
    if (fileInputRef.current) {
      fileInputRef.current.value = '';
    }
  };

  const getFileIcon = (filename) => {
    if (!filename) return '📄';
    const ext = filename.toLowerCase().split('.').pop();
    switch (ext) {
      case 'csv': return '📊';
      case 'xlsx':
      case 'xls': return '📈';
      case 'pdf': return '📕';
      default: return '📄';
    }
  };

  const renderUploadStep = () => (
    <div className="import-step">
      <h3>Step 1: Upload File</h3>
      <p>Upload a CSV, Excel, or PDF file containing lead data</p>

      <div className="form-group">
        <label className="form-label">Organization *</label>
        <select
          value={importConfig.organization_id}
          onChange={(e) => setImportConfig(prev => ({ ...prev, organization_id: e.target.value }))}
          className="form-input"
          required
        >
          <option value="">Select Organization</option>
          {organizations.map(org => (
            <option key={org.id} value={org.id}>{org.name}</option>
          ))}
        </select>
      </div>

      <div
        className={`file-drop-zone ${dragActive ? 'active' : ''} ${file ? 'has-file' : ''}`}
        onDragEnter={handleDrag}
        onDragLeave={handleDrag}
        onDragOver={handleDrag}
        onDrop={handleDrop}
        onClick={() => fileInputRef.current?.click()}
      >
        <input
          ref={fileInputRef}
          type="file"
          accept=".csv,.xlsx,.xls,.pdf"
          onChange={handleFileInputChange}
          style={{ display: 'none' }}
        />
        
        {file ? (
          <div className="file-selected">
            <div className="file-icon">{getFileIcon(file.name)}</div>
            <div className="file-info">
              <div className="file-name">{file.name}</div>
              <div className="file-size">{(file.size / 1024 / 1024).toFixed(2)} MB</div>
              <div className="file-type">
                {supportedTypes[file.type] || file.name.split('.').pop().toUpperCase()}
              </div>
            </div>
            <button
              type="button"
              onClick={(e) => {
                e.stopPropagation();
                setFile(null);
                if (fileInputRef.current) fileInputRef.current.value = '';
              }}
              className="file-remove"
            >
              ✕
            </button>
          </div>
        ) : (
          <div className="file-drop-content">
            <div className="file-drop-icon">📁</div>
            <div className="file-drop-text">
              <strong>Click to upload</strong> or drag and drop
            </div>
            <div className="file-drop-hint">
              CSV, Excel (.xlsx/.xls), or PDF files up to 10MB
            </div>
          </div>
        )}
      </div>

      <div className="step-actions">
        <button onClick={onCancel} className="btn btn-outline">
          Cancel
        </button>
        <button
          onClick={parseFile}
          disabled={!file || !importConfig.organization_id || loading}
          className="btn"
        >
          {loading ? (
            <>
              <span className="spinner"></span>
              Parsing...
            </>
          ) : (
            'Parse File'
          )}
        </button>
      </div>
    </div>
  );

  const renderPreviewStep = () => (
    <div className="import-step">
      <h3>Step 2: Preview Data</h3>
      <p>Review the parsed data and field mappings</p>

      <div className="file-summary">
        <div className="summary-item">
          <label>File:</label>
          <span>{parseResult.file_info.filename} ({parseResult.file_info.file_type})</span>
        </div>
        <div className="summary-item">
          <label>Total Records:</label>
          <span>{parseResult.total_records}</span>
        </div>
        <div className="summary-item">
          <label>Valid Records:</label>
          <span className="text-green">{parseResult.valid_records_count}</span>
        </div>
        <div className="summary-item">
          <label>Invalid Records:</label>
          <span className="text-red">{parseResult.invalid_records_count}</span>
        </div>
      </div>

      {parseResult.invalid_records_count > 0 && (
        <div className="invalid-records">
          <h4>Invalid Records ({parseResult.invalid_records_count})</h4>
          <div className="invalid-records-list">
            {parseResult.invalid_records.map((record, index) => (
              <div key={index} className="invalid-record">
                <div className="record-row">Row {record.row}</div>
                <div className="record-errors">
                  {record.errors.map((error, i) => (
                    <div key={i} className="error-item">{error}</div>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {parseResult.valid_records_count > 0 && (
        <div className="preview-records">
          <h4>Preview Valid Records ({parseResult.valid_records_count})</h4>
          <div className="preview-table-container">
            <table className="preview-table">
              <thead>
                <tr>
                  {Object.keys(parseResult.preview_records[0] || {}).map(field => (
                    <th key={field}>{field.replace('_', ' ').toUpperCase()}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {parseResult.preview_records.map((record, index) => (
                  <tr key={index}>
                    {Object.values(record).map((value, i) => (
                      <td key={i}>{value || '-'}</td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      <div className="step-actions">
        <button onClick={resetImport} className="btn btn-outline">
          Back
        </button>
        <button
          onClick={() => setCurrentStep(3)}
          disabled={parseResult.valid_records_count === 0}
          className="btn"
        >
          Continue
        </button>
      </div>
    </div>
  );

  const renderConfigureStep = () => (
    <div className="import-step">
      <h3>Step 3: Configure Import</h3>
      <p>Set default values and import options</p>

      <div className="config-form">
        <div className="form-row">
          <div className="form-group">
            <label className="form-label">Default Status</label>
            <select
              value={importConfig.default_status}
              onChange={(e) => setImportConfig(prev => ({ ...prev, default_status: e.target.value }))}
              className="form-input"
            >
              <option value="new">New</option>
              <option value="contacted">Contacted</option>
              <option value="qualified">Qualified</option>
              <option value="nurturing">Nurturing</option>
            </select>
          </div>

          <div className="form-group">
            <label className="form-label">Default Priority</label>
            <select
              value={importConfig.default_priority}
              onChange={(e) => setImportConfig(prev => ({ ...prev, default_priority: e.target.value }))}
              className="form-input"
            >
              <option value="low">Low</option>
              <option value="medium">Medium</option>
              <option value="high">High</option>
              <option value="urgent">Urgent</option>
            </select>
          </div>
        </div>

        <div className="form-group">
          <label className="form-label">
            <input
              type="checkbox"
              checked={importConfig.skip_duplicates}
              onChange={(e) => setImportConfig(prev => ({ ...prev, skip_duplicates: e.target.checked }))}
              className="form-checkbox"
            />
            Skip duplicate emails
          </label>
          <div className="form-hint">
            Leads with existing email addresses in this organization will be skipped
          </div>
        </div>
      </div>

      <div className="import-summary">
        <h4>Import Summary</h4>
        <div className="summary-grid">
          <div className="summary-item">
            <label>Records to Import:</label>
            <span>{parseResult.valid_records_count}</span>
          </div>
          <div className="summary-item">
            <label>Default Status:</label>
            <span>{importConfig.default_status}</span>
          </div>
          <div className="summary-item">
            <label>Default Priority:</label>
            <span>{importConfig.default_priority}</span>
          </div>
          <div className="summary-item">
            <label>Skip Duplicates:</label>
            <span>{importConfig.skip_duplicates ? 'Yes' : 'No'}</span>
          </div>
        </div>
      </div>

      <div className="step-actions">
        <button onClick={() => setCurrentStep(2)} className="btn btn-outline">
          Back
        </button>
        <button
          onClick={startImport}
          disabled={loading}
          className="btn"
        >
          {loading ? (
            <>
              <span className="spinner"></span>
              Starting Import...
            </>
          ) : (
            'Start Import'
          )}
        </button>
      </div>
    </div>
  );

  const renderProgressStep = () => (
    <div className="import-step">
      <h3>Step 4: Import Progress</h3>
      <p>Importing your leads...</p>

      {importProgress && (
        <div className="import-progress">
          <div className="progress-stats">
            <div className="stat-item">
              <div className="stat-value">{importProgress.imported_count}</div>
              <div className="stat-label">Imported</div>
            </div>
            <div className="stat-item">
              <div className="stat-value">{importProgress.failed_count}</div>
              <div className="stat-label">Failed</div>
            </div>
            <div className="stat-item">
              <div className="stat-value">{importProgress.valid_records_count}</div>
              <div className="stat-label">Total</div>
            </div>
          </div>

          <div className="progress-bar-container">
            <div className="progress-bar">
              <div
                className="progress-fill"
                style={{ width: `${importProgress.progress_percentage}%` }}
              ></div>
            </div>
            <div className="progress-text">
              {Math.round(importProgress.progress_percentage)}% Complete
            </div>
          </div>

          <div className="progress-status">
            Status: <span className={`status-${importProgress.status}`}>
              {importProgress.status.toUpperCase()}
            </span>
          </div>

          {importProgress.errors.length > 0 && (
            <div className="import-errors">
              <h4>Import Errors</h4>
              <div className="error-list">
                {importProgress.errors.slice(0, 10).map((error, index) => (
                  <div key={index} className="error-item">{error}</div>
                ))}
                {importProgress.errors.length > 10 && (
                  <div className="error-more">
                    ... and {importProgress.errors.length - 10} more errors
                  </div>
                )}
              </div>
            </div>
          )}

          {importProgress.status === 'completed' && (
            <div className="import-complete">
              <div className="success-icon">✅</div>
              <h4>Import Completed Successfully!</h4>
              <p>
                {importProgress.imported_count} leads imported successfully
                {importProgress.failed_count > 0 && ` (${importProgress.failed_count} failed)`}
              </p>
            </div>
          )}
        </div>
      )}

      <div className="step-actions">
        {importProgress?.status === 'completed' && (
          <button onClick={() => onImportComplete && onImportComplete(importProgress)} className="btn">
            View Imported Leads
          </button>
        )}
        {importProgress?.status === 'failed' && (
          <button onClick={resetImport} className="btn">
            Try Again
          </button>
        )}
      </div>
    </div>
  );

  return (
    <div className="import-leads">
      <div className="import-header">
        <h2>Import Leads</h2>
        <div className="import-steps">
          <div className={`step ${currentStep >= 1 ? 'active' : ''} ${currentStep > 1 ? 'completed' : ''}`}>
            <span className="step-number">1</span>
            <span className="step-label">Upload</span>
          </div>
          <div className={`step ${currentStep >= 2 ? 'active' : ''} ${currentStep > 2 ? 'completed' : ''}`}>
            <span className="step-number">2</span>
            <span className="step-label">Preview</span>
          </div>
          <div className={`step ${currentStep >= 3 ? 'active' : ''} ${currentStep > 3 ? 'completed' : ''}`}>
            <span className="step-number">3</span>
            <span className="step-label">Configure</span>
          </div>
          <div className={`step ${currentStep >= 4 ? 'active' : ''}`}>
            <span className="step-number">4</span>
            <span className="step-label">Import</span>
          </div>
        </div>
      </div>

      {error && (
        <div className="alert alert-error">
          {error}
        </div>
      )}

      <div className="import-content">
        {currentStep === 1 && renderUploadStep()}
        {currentStep === 2 && renderPreviewStep()}
        {currentStep === 3 && renderConfigureStep()}
        {currentStep === 4 && renderProgressStep()}
      </div>
    </div>
  );
};

export default ImportLeads;
