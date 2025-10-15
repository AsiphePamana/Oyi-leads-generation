import React, { useState, useEffect } from 'react';
import { Button } from './ui/Button';
import { X, Plus, Sparkles, Eye, Code, Type, Send } from 'lucide-react';
import { templateApi, EmailTemplate, TemplateType, TemplateVariables } from '../services/templateApi';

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
  const [loading, setLoading] = useState(false);
  const [saving, setSaving] = useState(false);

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
    }
  }, [template, isOpen, organizationId]);

  const templateTypes = [
    { value: 'cold_outreach', label: 'Cold Outreach', icon: '📧' },
    { value: 'follow_up', label: 'Follow-up', icon: '🔄' },
    { value: 'meeting_request', label: 'Meeting Request', icon: '📅' },
    { value: 'thank_you', label: 'Thank You', icon: '🙏' },
    { value: 'nurture', label: 'Nurture', icon: '🌱' },
    { value: 'promotional', label: 'Promotional', icon: '🎁' },
    { value: 'custom', label: 'Custom', icon: '✨' }
  ];

  const handleChange = (field: string, value: any) => {
    setFormData(prev => ({ ...prev, [field]: value }));
  };

  const insertVariable = (variable: string, field: 'subject' | 'html_content' | 'text_content') => {
    const textarea = document.getElementById(field) as HTMLTextAreaElement | HTMLInputElement;
    if (textarea) {
      const start = textarea.selectionStart || 0;
      const end = textarea.selectionEnd || 0;
      const text = formData[field];
      const before = text.substring(0, start);
      const after = text.substring(end);
      const newText = before + `{{ ${variable} }}` + after;
      
      handleChange(field, newText);
      
      // Refocus and set cursor position
      setTimeout(() => {
        textarea.focus();
        const newPosition = start + variable.length + 6;
        textarea.setSelectionRange(newPosition, newPosition);
      }, 0);
    }
  };

  const handlePreview = async () => {
    if (!template?.id) {
      // Show preview with sample data
      setPreviewData({
        subject: formData.subject,
        html_content: formData.html_content,
        text_content: formData.text_content,
        variables_used: {
          first_name: 'John',
          last_name: 'Doe',
          company: 'Example Corp',
          job_title: 'Marketing Manager'
        }
      });
      setActiveTab('preview');
      return;
    }

    try {
      setLoading(true);
      const response = await templateApi.previewTemplate(template.id);
      setPreviewData(response.data);
      setActiveTab('preview');
    } catch (error) {
      console.error('Error loading preview:', error);
      alert('Failed to load preview');
    } finally {
      setLoading(false);
    }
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
        <form onSubmit={handleSubmit} className="flex-1 overflow-y-auto">
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 p-6">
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
                      disabled={loading}
                    >
                      <Eye className="h-3 w-3 mr-1" />
                      Preview
                    </Button>
                  </div>
                </div>

                {/* HTML Content */}
                {activeTab === 'html' && (
                  <textarea
                    id="html_content"
                    required
                    value={formData.html_content}
                    onChange={(e) => handleChange('html_content', e.target.value)}
                    rows={16}
                    placeholder={`<html>
<body>
  <h1>Hi {{ first_name }}!</h1>
  
  <p>I'm reaching out from {{ organization_name }}.</p>
  
  <p>I noticed {{ company }} is doing great work...</p>
  
  <p>Best regards,<br>
  {{ sender_full_name }}</p>
  
  <p><small><a href="{{ unsubscribe_link }}">Unsubscribe</a></small></p>
</body>
</html>`}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent font-mono text-sm"
                  />
                )}

                {/* Text Content */}
                {activeTab === 'text' && (
                  <textarea
                    id="text_content"
                    value={formData.text_content}
                    onChange={(e) => handleChange('text_content', e.target.value)}
                    rows={16}
                    placeholder={`Hi {{ first_name }},

I'm reaching out from {{ organization_name }}.

I noticed {{ company }} is doing great work...

Best regards,
{{ sender_full_name }}

Unsubscribe: {{ unsubscribe_link }}`}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent font-mono text-sm"
                  />
                )}

                {/* Preview */}
                {activeTab === 'preview' && previewData && (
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
                )}

                <p className="text-xs text-gray-500 mt-1">
                  Use {'{{ variable }}'} for personalization. Click variables on the right to insert.
                </p>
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
