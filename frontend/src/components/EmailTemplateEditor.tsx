import React, { useState, useEffect } from 'react';
import { Button } from './ui/Button';
import { X, Plus, Sparkles, Eye, Code, Type, Send, Paperclip, Upload, Trash2, FileText } from 'lucide-react';
import { templateApi, EmailTemplate, TemplateType, TemplateVariables } from '../services/templateApi';
import { RichTextEditor } from './RichTextEditor';
import { API_URL } from '../lib/api';

interface EmailTemplateEditorProps {
  isOpen: boolean;
  onClose: () => void;
  onSave: (template: any) => Promise<void>;
  template?: EmailTemplate | null;
  organizationId: number;
}

export const EmailTemplateEditor: React.FC<EmailTemplateEditorProps> = ({
  isOpen,
  onClose,
  onSave,
  template,
  organizationId
}) => {
  const [formData, setFormData] = useState({
    name: '',
    description: '',
    template_type: 'cold_outreach' as TemplateType,
    subject: '',
    html_content: '',
    text_content: '',
    is_active: true,
    is_default: false,
    organization_id: organizationId
  });

  const [activeTab, setActiveTab] = useState<'html' | 'text' | 'preview'>('html');
  const [availableVariables, setAvailableVariables] = useState<TemplateVariables | null>(null);
  const [previewData, setPreviewData] = useState<any>(null);
  const [saving, setSaving] = useState(false);
  const [editorKey, setEditorKey] = useState(0); // Force re-render of editor when needed
  const [attachments, setAttachments] = useState<any[]>([]);
  const [uploading, setUploading] = useState(false);

  // Load available variables
  useEffect(() => {
    const loadVariables = async () => {
      try {
        const response = await templateApi.getAvailableVariables();
        setAvailableVariables(response.data);
      } catch (error) {
        console.error('Error loading variables:', error);
      }
    };
    if (isOpen) {
      loadVariables();
    }
  }, [isOpen]);

  // Load template data when editing
  useEffect(() => {
    if (template) {
      setFormData({
        name: template.name,
        description: template.description || '',
        template_type: template.template_type,
        subject: template.subject,
        html_content: template.html_content || '',
        text_content: template.text_content || '',
        is_active: template.is_active,
        is_default: template.is_default,
        organization_id: template.organization_id
      });
      // Load attachments if available
      setAttachments(template.attachments || []);
    } else {
      setFormData({
        name: '',
        description: '',
        template_type: 'cold_outreach',
        subject: '',
        html_content: '',
        text_content: '',
        is_active: true,
        is_default: false,
        organization_id: organizationId
      });
      setAttachments([]);
    }
    // Force re-render of rich text editor when template changes
    setEditorKey(prev => prev + 1);
  }, [template, isOpen, organizationId]);

  const templateTypes = [
    { value: 'cold_outreach', label: 'Cold Outreach', icon: '' },
    { value: 'follow_up', label: 'Follow-up', icon: '' },
    { value: 'meeting_request', label: 'Meeting Request', icon: '' },
    { value: 'thank_you', label: 'Thank You', icon: '' },
    { value: 'nurture', label: 'Nurture', icon: '' },
    { value: 'promotional', label: 'Promotional', icon: '' },
    { value: 'custom', label: 'Custom', icon: '' }
  ];

  const handleChange = (field: string, value: any) => {
    console.log(`[CHANGE] Field: ${field}, Value length: ${value?.length || 0}`);
    if (field === 'html_content' || field === 'text_content') {
      console.log(`[CHANGE] ${field} content:`, value?.substring(0, 100) + '...');
    }
    setFormData(prev => ({ ...prev, [field]: value }));
  };

  const insertVariable = (variable: string, field: 'subject' | 'html_content' | 'text_content') => {
    const variableText = `{{ ${variable} }}`;
    
    if (field === 'subject' || field === 'text_content') {
      // Handle textarea fields (subject line and text content)
      const textarea = document.getElementById(field) as HTMLTextAreaElement | HTMLInputElement;
      if (textarea) {
        const start = textarea.selectionStart || 0;
        const end = textarea.selectionEnd || 0;
        const text = formData[field];
        const before = text.substring(0, start);
        const after = text.substring(end);
        const newText = before + variableText + after;
        
        handleChange(field, newText);
        
        // Refocus and set cursor position
        setTimeout(() => {
          textarea.focus();
          const newPosition = start + variableText.length;
          textarea.setSelectionRange(newPosition, newPosition);
        }, 0);
      }
    } else if (field === 'html_content') {
      // For rich text editor, append to current content
      // User can position variables by typing directly or clicking to append
      const currentContent = formData.html_content;
      const newContent = currentContent + ` ${variableText}`;
      handleChange('html_content', newContent);
    }
  };

  const handlePreview = async () => {
    // Always use local client-side preview for reliability
    // This works for both saved and unsaved templates
    const sampleVariables = {
      // Lead variables
      first_name: 'John',
      last_name: 'Doe',
      full_name: 'John Doe',
      email: 'john.doe@example.com',
      company: 'Example Corp',
      job_title: 'Marketing Manager',
      phone: '+1 (555) 123-4567',
      website: 'https://example.com',
      location: 'New York, NY',
      industry: 'Technology',
      
      // Organization variables
      organization_name: 'Your Company',
      organization_website: 'https://yourcompany.com',
      organization_phone: '+1 (555) 987-6543',
      
      // Sender variables
      sender_first_name: 'Jane',
      sender_last_name: 'Smith',
      sender_full_name: 'Jane Smith',
      sender_email: 'jane.smith@yourcompany.com',
      
      // System variables
      current_date: new Date().toLocaleDateString('en-US', { 
        year: 'numeric', 
        month: 'long', 
        day: 'numeric' 
      }),
      unsubscribe_link: 'https://yourcompany.com/unsubscribe',
      tracking_pixel: ''
    };

    // Simple template variable replacement function
    const renderContent = (content: string): string => {
      if (!content) return '';
      
      // Replace all {{variable}} patterns with sample data
      return content.replace(/\{\{\s*(\w+)\s*\}\}/g, (match, variable) => {
        return sampleVariables[variable as keyof typeof sampleVariables] || match;
      });
    };

    // Helper to check if HTML content is actually empty (ignoring whitespace and empty tags)
    const isContentEmpty = (html: string | undefined): boolean => {
      if (!html) return true;
      const stripped = html.replace(/<[^>]*>/g, '').trim();
      return stripped.length === 0;
    };

    // Determine which content to preview
    // Priority: HTML content if it has actual text, otherwise text content
    const htmlContent = formData.html_content?.trim();
    const textContent = formData.text_content?.trim();
    
    const htmlIsEmpty = isContentEmpty(htmlContent);
    const textIsEmpty = isContentEmpty(textContent);
    
    console.log(' htmlContent (trimmed):', htmlContent);
    console.log(' htmlContent length:', htmlContent?.length || 0);
    console.log(' htmlContent isEmpty:', htmlIsEmpty);
    console.log(' textContent (trimmed):', textContent);
    console.log(' textContent length:', textContent?.length || 0);
    console.log(' textContent isEmpty:', textIsEmpty);
    
    // Create preview with rendered content
    const previewContent = {
      subject: renderContent(formData.subject),
      html_content: !htmlIsEmpty && htmlContent ? renderContent(htmlContent) : '',
      text_content: !textIsEmpty && textContent ? renderContent(textContent) : '',
      variables_used: sampleVariables
    };
    
    console.log(' Preview will show:', previewContent.html_content || previewContent.text_content);
    console.log(' PREVIEW DEBUG - END');
    
    setPreviewData(previewContent);
    setActiveTab('preview');
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    try {
      await onSave(formData);
      onClose();
    } catch (error) {
      console.error('Error saving template:', error);
    } finally {
      setSaving(false);
    }
  };

  const handleGenerateWithAI = () => {
    alert('AI email generation will be available in Day 22!\n\nThis will generate:\n- Compelling subject line\n- Personalized email body\n- Optimized for engagement');
  };

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = e.target.files;
    if (!files || files.length === 0) return;

    console.log('Template object:', template);
    console.log('Template ID:', template?.id);

    if (!template?.id) {
      alert('Please save the template first before uploading attachments');
      return;
    }

    setUploading(true);
    const file = files[0];
    console.log('Uploading file:', file.name, 'Size:', file.size);

    try {
      const formData = new FormData();
      formData.append('file', file);

      const response = await fetch(`${API_URL}/email-templates/${template.id}/attachments/upload`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('token')}`
        },
        body: formData
      });

      if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Upload failed');
      }

      const result = await response.json();
      setAttachments(prev => [...prev, result.attachment]);
      alert('File uploaded successfully!');
    } catch (error: any) {
      console.error('Upload error:', error);
      alert(error.message || 'Failed to upload file');
    } finally {
      setUploading(false);
      e.target.value = '';
    }
  };

  const handleDeleteAttachment = async (filename: string) => {
    if (!template?.id) return;

    if (!confirm(`Are you sure you want to delete "${filename}"?`)) {
      return;
    }

    try {
      const response = await fetch(
        `${API_URL}/email-templates/${template.id}/attachments/${encodeURIComponent(filename)}`,
        {
          method: 'DELETE',
          headers: {
            'Authorization': `Bearer ${localStorage.getItem('token')}`
          }
        }
      );

      if (!response.ok) {
        throw new Error('Failed to delete attachment');
      }

      setAttachments(prev => prev.filter(att => att.filename !== filename));
      alert('Attachment deleted successfully!');
    } catch (error) {
      console.error('Delete error:', error);
      alert('Failed to delete attachment');
    }
  };

  const formatFileSize = (bytes: number): string => {
    if (bytes < 1024) return bytes + ' B';
    if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
    return (bytes / (1024 * 1024)).toFixed(1) + ' MB';
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
      <div className="bg-white rounded-lg max-w-6xl w-full max-h-[90vh] overflow-hidden flex flex-col">
        {/* Header */}
        <div className="bg-white border-b border-gray-200 px-6 py-4 flex items-center justify-between">
          <div>
            <h2 className="text-2xl font-bold text-gray-900">
              {template ? 'Edit Email Template' : 'Create Email Template'}
            </h2>
            <p className="text-sm text-gray-600 mt-1">
              Create professional email templates with personalization variables
            </p>
          </div>
          <button
            onClick={onClose}
            className="text-gray-400 hover:text-gray-600 transition-colors"
          >
            <X className="h-6 w-6" />
          </button>
        </div>

        {/* Form */}
        <form onSubmit={handleSubmit} className="flex-1 overflow-y-auto bg-gray-50">
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 p-6 bg-white">
            {/* Left Column - Form Fields */}
            <div className="lg:col-span-2 space-y-6">
              {/* Template Name */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Template Name *
                </label>
                <input
                  type="text"
                  required
                  value={formData.name}
                  onChange={(e) => handleChange('name', e.target.value)}
                  placeholder="e.g., Cold Outreach - Tech Companies"
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                />
              </div>

              {/* Description */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Description
                </label>
                <input
                  type="text"
                  value={formData.description}
                  onChange={(e) => handleChange('description', e.target.value)}
                  placeholder="Brief description of this template"
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                />
              </div>

              {/* Template Type */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Template Type *
                </label>
                <div className="grid grid-cols-2 md:grid-cols-4 gap-2">
                  {templateTypes.map(type => (
                    <button
                      key={type.value}
                      type="button"
                      onClick={() => handleChange('template_type', type.value)}
                      className={`p-3 border rounded-lg text-sm font-medium transition-all ${
                        formData.template_type === type.value
                          ? 'border-blue-500 bg-blue-50 text-blue-700'
                          : 'border-gray-300 hover:border-gray-400'
                      }`}
                    >
                      <div className="text-2xl mb-1">{type.icon}</div>
                      {type.label}
                    </button>
                  ))}
                </div>
              </div>

              {/* Subject Line */}
              <div>
                <div className="flex items-center justify-between mb-2">
                  <label className="block text-sm font-medium text-gray-700">
                    Subject Line *
                  </label>
                  <Button
                    type="button"
                    variant="outline"
                    size="sm"
                    onClick={handleGenerateWithAI}
                    className="flex items-center gap-1"
                  >
                    <Sparkles className="h-3 w-3" />
                    AI Generate
                  </Button>
                </div>
                <input
                  id="subject"
                  type="text"
                  required
                  value={formData.subject}
                  onChange={(e) => handleChange('subject', e.target.value)}
                  placeholder="e.g., Transform {{ company }}'s Digital Presence"
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                />
                <p className="text-xs text-gray-500 mt-1">
                  Use {'{{ variable }}'} for personalization
                </p>
              </div>

              {/* Email Content Tabs */}
              <div>
                <div className="flex items-center justify-between mb-2">
                  <label className="block text-sm font-medium text-gray-700">
                    Email Content *
                  </label>
                  <div className="flex gap-2">
                    <Button
                      type="button"
                      variant="outline"
                      size="sm"
                      onClick={() => setActiveTab('html')}
                      className={activeTab === 'html' ? 'bg-blue-50' : ''}
                    >
                      <Code className="h-3 w-3 mr-1" />
                      HTML
                    </Button>
                    <Button
                      type="button"
                      variant="outline"
                      size="sm"
                      onClick={() => setActiveTab('text')}
                      className={activeTab === 'text' ? 'bg-blue-50' : ''}
                    >
                      <Type className="h-3 w-3 mr-1" />
                      Text
                    </Button>
                    <Button
                      type="button"
                      variant="outline"
                      size="sm"
                      onClick={handlePreview}
                    >
                      <Eye className="h-3 w-3 mr-1" />
                      Preview
                    </Button>
                  </div>
                </div>

                {/* HTML Content with Rich Text Editor */}
                {activeTab === 'html' && (
                  <RichTextEditor
                    key={editorKey}
                    content={formData.html_content}
                    onChange={(html) => handleChange('html_content', html)}
                    placeholder="Type your email content here... Use the toolbar above for formatting and click variables on the right to insert personalization."
                  />
                )}

                {/* Text Content with Rich Text Editor */}
                {activeTab === 'text' && (
                  <RichTextEditor
                    key={`text-${editorKey}`}
                    content={formData.text_content}
                    onChange={(html) => handleChange('text_content', html)}
                    placeholder="Type your plain text email content here... Use the toolbar above for formatting and click variables on the right to insert personalization."
                  />
                )}

                {/* Preview */}
                {activeTab === 'preview' && previewData && (
                  <div className="space-y-3">
                    {/* Preview Info Banner */}
                    <div className="bg-blue-50 border border-blue-200 rounded-lg p-3">
                      <p className="text-xs text-blue-700 flex items-center gap-2">
                        <Eye className="h-3 w-3" />
                        <span>Preview with sample data - actual emails will use real lead information</span>
                      </p>
                    </div>
                    
                    {/* Email Preview */}
                    <div className="border border-gray-300 rounded-lg p-4 bg-gray-50">
                      <div className="bg-white rounded-lg p-6 shadow-sm">
                        <div className="border-b pb-4 mb-4">
                          <p className="text-xs text-gray-500 mb-1">Subject:</p>
                          <p className="font-semibold text-gray-900">{previewData.subject}</p>
                        </div>
                        <div 
                          className="prose max-w-none"
                          dangerouslySetInnerHTML={{ __html: previewData.html_content || previewData.text_content }}
                        />
                      </div>
                    </div>
                  </div>
                )}

                <p className="text-xs text-gray-500 mt-1">
                  Use {'{{ variable }}'} for personalization. Click variables on the right to insert.
                </p>
              </div>

              {/* Attachments Section */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  <Paperclip className="inline h-4 w-4 mr-1" />
                  Attachments
                </label>
                
                {/* Upload Button */}
                <div className="flex items-center gap-3 mb-3">
                  <input
                    type="file"
                    id="file-upload-input"
                    onChange={handleFileUpload}
                    className="hidden"
                    accept=".pdf,.doc,.docx,.txt,.jpg,.jpeg,.png,.gif,.xls,.xlsx,.csv,.ppt,.pptx,.zip,.rar"
                    disabled={uploading || !template?.id}
                  />
                  <label
                    htmlFor="file-upload-input"
                    className={`inline-flex items-center gap-2 px-4 py-2 text-sm font-medium rounded-lg border transition-colors ${
                      uploading || !template?.id
                        ? 'bg-gray-100 text-gray-400 border-gray-300 cursor-not-allowed'
                        : 'bg-white text-gray-700 border-gray-300 hover:bg-gray-50 cursor-pointer'
                    }`}
                  >
                    <Upload className="h-4 w-4" />
                    {uploading ? 'Uploading...' : 'Upload File'}
                  </label>
                  <span className="text-xs text-gray-500">
                    Max 10MB • PDF, DOC, Images, etc.
                  </span>
                </div>

                {/* Save first message */}
                {!template?.id && (
                  <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-3 mb-3">
                    <p className="text-xs text-yellow-700">
                      💡 Save the template first to enable file attachments
                    </p>
                  </div>
                )}

                {/* Attachments List */}
                {attachments.length > 0 && (
                  <div className="space-y-2">
                    {attachments.map((attachment, index) => (
                      <div 
                        key={index}
                        className="flex items-center justify-between bg-gray-50 border border-gray-200 rounded-lg p-3"
                      >
                        <div className="flex items-center gap-3 flex-1 min-w-0">
                          <FileText className="h-5 w-5 text-blue-500 flex-shrink-0" />
                          <div className="flex-1 min-w-0">
                            <p className="text-sm font-medium text-gray-900 truncate">
                              {attachment.filename}
                            </p>
                            <p className="text-xs text-gray-500">
                              {formatFileSize(attachment.size)}
                            </p>
                          </div>
                        </div>
                        <Button
                          type="button"
                          variant="ghost"
                          size="sm"
                          onClick={() => handleDeleteAttachment(attachment.filename)}
                          className="text-red-600 hover:text-red-700 hover:bg-red-50 flex-shrink-0"
                        >
                          <Trash2 className="h-4 w-4" />
                        </Button>
                      </div>
                    ))}
                  </div>
                )}

                {attachments.length === 0 && template?.id && (
                  <div className="text-center py-6 border-2 border-dashed border-gray-300 rounded-lg">
                    <Paperclip className="h-8 w-8 text-gray-400 mx-auto mb-2" />
                    <p className="text-sm text-gray-500">No attachments yet</p>
                    <p className="text-xs text-gray-400 mt-1">Upload files to include with emails</p>
                  </div>
                )}
              </div>

              {/* Settings */}
              <div className="flex items-center gap-6">
                <label className="flex items-center gap-2">
                  <input
                    type="checkbox"
                    checked={formData.is_active}
                    onChange={(e) => handleChange('is_active', e.target.checked)}
                    className="rounded border-gray-300 text-blue-600 focus:ring-blue-500"
                  />
                  <span className="text-sm text-gray-700">Active</span>
                </label>
                <label className="flex items-center gap-2">
                  <input
                    type="checkbox"
                    checked={formData.is_default}
                    onChange={(e) => handleChange('is_default', e.target.checked)}
                    className="rounded border-gray-300 text-blue-600 focus:ring-blue-500"
                  />
                  <span className="text-sm text-gray-700">Set as default</span>
                </label>
              </div>
            </div>

            {/* Right Column - Variables */}
            <div className="space-y-4">
              <div className="sticky top-0">
                <h3 className="text-sm font-semibold text-gray-900 mb-3">
                  Available Variables
                </h3>

                {availableVariables && (
                  <div className="space-y-4">
                    {/* Lead Variables */}
                    <div>
                      <p className="text-xs font-medium text-gray-700 mb-2">Lead Variables</p>
                      <div className="space-y-1">
                        {availableVariables.lead_variables.map(variable => (
                          <button
                            key={variable}
                            type="button"
                            onClick={() => insertVariable(variable, activeTab === 'text' ? 'text_content' : activeTab === 'html' ? 'html_content' : 'subject')}
                            className="w-full text-left px-3 py-1.5 text-xs bg-blue-50 text-blue-700 rounded hover:bg-blue-100 transition-colors"
                          >
                            {'{{ ' + variable + ' }}'}
                          </button>
                        ))}
                      </div>
                    </div>

                    {/* Organization Variables */}
                    <div>
                      <p className="text-xs font-medium text-gray-700 mb-2">Organization</p>
                      <div className="space-y-1">
                        {availableVariables.organization_variables.map(variable => (
                          <button
                            key={variable}
                            type="button"
                            onClick={() => insertVariable(variable, activeTab === 'text' ? 'text_content' : activeTab === 'html' ? 'html_content' : 'subject')}
                            className="w-full text-left px-3 py-1.5 text-xs bg-green-50 text-green-700 rounded hover:bg-green-100 transition-colors"
                          >
                            {'{{ ' + variable + ' }}'}
                          </button>
                        ))}
                      </div>
                    </div>

                    {/* Sender Variables */}
                    <div>
                      <p className="text-xs font-medium text-gray-700 mb-2">Sender</p>
                      <div className="space-y-1">
                        {availableVariables.user_variables.map(variable => (
                          <button
                            key={variable}
                            type="button"
                            onClick={() => insertVariable(variable, activeTab === 'text' ? 'text_content' : activeTab === 'html' ? 'html_content' : 'subject')}
                            className="w-full text-left px-3 py-1.5 text-xs bg-purple-50 text-purple-700 rounded hover:bg-purple-100 transition-colors"
                          >
                            {'{{ ' + variable + ' }}'}
                          </button>
                        ))}
                      </div>
                    </div>

                    {/* System Variables */}
                    <div>
                      <p className="text-xs font-medium text-gray-700 mb-2">System</p>
                      <div className="space-y-1">
                        {availableVariables.custom_variables.map(variable => (
                          <button
                            key={variable}
                            type="button"
                            onClick={() => insertVariable(variable, activeTab === 'text' ? 'text_content' : activeTab === 'html' ? 'html_content' : 'subject')}
                            className="w-full text-left px-3 py-1.5 text-xs bg-gray-100 text-gray-700 rounded hover:bg-gray-200 transition-colors"
                          >
                            {'{{ ' + variable + ' }}'}
                          </button>
                        ))}
                      </div>
                    </div>
                  </div>
                )}
              </div>
            </div>
          </div>

          {/* Footer Actions */}
          <div className="border-t border-gray-200 px-6 py-4 bg-gray-50 flex items-center justify-end gap-3">
            <Button
              type="button"
              variant="outline"
              onClick={onClose}
              disabled={saving}
            >
              Cancel
            </Button>
            <Button type="submit" disabled={saving}>
              {saving ? 'Saving...' : template ? 'Update Template' : 'Create Template'}
            </Button>
          </div>
        </form>
      </div>
    </div>
  );
};
