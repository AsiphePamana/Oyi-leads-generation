import React, { useState, useEffect } from 'react';
import { Button } from './ui/Button';
import { X, Plus, Sparkles } from 'lucide-react';

interface EmailTemplate {
  id?: number;
  name: string;
  category: string;
  subject: string;
  body: string;
  variables: string[];
}

interface TemplateModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSave: (template: EmailTemplate) => void;
  template?: EmailTemplate | null;
}

export const TemplateModal: React.FC<TemplateModalProps> = ({
  isOpen,
  onClose,
  onSave,
  template
}) => {
  const [formData, setFormData] = useState<EmailTemplate>({
    name: '',
    category: 'cold_outreach',
    subject: '',
    body: '',
    variables: []
  });

  const [customVariable, setCustomVariable] = useState('');

  useEffect(() => {
    if (template) {
      setFormData(template);
    } else {
      setFormData({
        name: '',
        category: 'cold_outreach',
        subject: '',
        body: '',
        variables: []
      });
    }
  }, [template, isOpen]);

  const categories = [
    { value: 'cold_outreach', label: 'Cold Outreach' },
    { value: 'follow_up', label: 'Follow-up' },
    { value: 'meeting', label: 'Meeting Request' },
    { value: 'nurture', label: 'Nurture' },
    { value: 'other', label: 'Other' }
  ];

  const commonVariables = [
    'contact_name',
    'first_name',
    'last_name',
    'company_name',
    'job_title',
    'industry',
    'location',
    'email'
  ];

  const handleChange = (field: keyof EmailTemplate, value: any) => {
    setFormData(prev => ({ ...prev, [field]: value }));
  };

  const insertVariable = (variable: string) => {
    const textarea = document.getElementById('email-body') as HTMLTextAreaElement;
    if (textarea) {
      const start = textarea.selectionStart;
      const end = textarea.selectionEnd;
      const text = formData.body;
      const before = text.substring(0, start);
      const after = text.substring(end);
      const newText = before + `{${variable}}` + after;
      
      handleChange('body', newText);
      
      // Add variable to list if not already there
      if (!formData.variables.includes(variable)) {
        handleChange('variables', [...formData.variables, variable]);
      }
      
      // Refocus textarea
      setTimeout(() => {
        textarea.focus();
        textarea.setSelectionRange(start + variable.length + 2, start + variable.length + 2);
      }, 0);
    }
  };

  const addCustomVariable = () => {
    if (customVariable && !formData.variables.includes(customVariable)) {
      handleChange('variables', [...formData.variables, customVariable]);
      insertVariable(customVariable);
      setCustomVariable('');
    }
  };

  const removeVariable = (variable: string) => {
    handleChange('variables', formData.variables.filter(v => v !== variable));
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onSave(formData);
    onClose();
  };

  const handleGenerateWithAI = () => {
    // Placeholder for AI generation
    alert('AI email generation will be available once OpenAI API is configured.\n\nThis will generate:\n- Compelling subject line\n- Personalized email body\n- Suggested variables');
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
      <div className="bg-white rounded-lg max-w-4xl w-full max-h-[90vh] overflow-y-auto">
        {/* Header */}
        <div className="sticky top-0 bg-white border-b border-gray-200 px-6 py-4 flex items-center justify-between">
          <h2 className="text-2xl font-bold text-gray-900">
            {template ? 'Edit Template' : 'Create New Template'}
          </h2>
          <button
            onClick={onClose}
            className="text-gray-400 hover:text-gray-600 transition-colors"
          >
            <X className="h-6 w-6" />
          </button>
        </div>

        {/* Form */}
        <form onSubmit={handleSubmit} className="p-6 space-y-6">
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

          {/* Category */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Category *
            </label>
            <select
              required
              value={formData.category}
              onChange={(e) => handleChange('category', e.target.value)}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            >
              {categories.map(cat => (
                <option key={cat.value} value={cat.value}>{cat.label}</option>
              ))}
            </select>
          </div>

          {/* Subject Line */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Subject Line *
            </label>
            <input
              type="text"
              required
              value={formData.subject}
              onChange={(e) => handleChange('subject', e.target.value)}
              placeholder="e.g., Transform {company_name}'s Digital Presence"
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            />
            <p className="text-xs text-gray-500 mt-1">
              Use {'{variable_name}'} for personalization
            </p>
          </div>

          {/* Email Body */}
          <div>
            <div className="flex items-center justify-between mb-2">
              <label className="block text-sm font-medium text-gray-700">
                Email Body *
              </label>
              <Button
                type="button"
                variant="outline"
                size="sm"
                onClick={handleGenerateWithAI}
                className="flex items-center gap-1"
              >
                <Sparkles className="h-4 w-4" />
                Generate with AI
              </Button>
            </div>
            <textarea
              id="email-body"
              required
              value={formData.body}
              onChange={(e) => handleChange('body', e.target.value)}
              rows={12}
              placeholder="Hi {contact_name},&#10;&#10;I noticed {company_name} is doing great work in the {industry} space...&#10;&#10;Best regards,&#10;SICS Digital Agency"
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent font-mono text-sm"
            />
            <p className="text-xs text-gray-500 mt-1">
              Use {'{variable_name}'} for personalization. Click variables below to insert.
            </p>
          </div>

          {/* Variables Section */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Variables
            </label>
            
            {/* Common Variables */}
            <div className="mb-3">
              <p className="text-xs text-gray-600 mb-2">Common variables (click to insert):</p>
              <div className="flex flex-wrap gap-2">
                {commonVariables.map(variable => (
                  <button
                    key={variable}
                    type="button"
                    onClick={() => insertVariable(variable)}
                    className="px-3 py-1 text-sm bg-blue-50 text-blue-700 rounded-full hover:bg-blue-100 transition-colors"
                  >
                    {`{${variable}}`}
                  </button>
                ))}
              </div>
            </div>

            {/* Custom Variable */}
            <div className="mb-3">
              <p className="text-xs text-gray-600 mb-2">Add custom variable:</p>
              <div className="flex gap-2">
                <input
                  type="text"
                  value={customVariable}
                  onChange={(e) => setCustomVariable(e.target.value)}
                  placeholder="variable_name"
                  className="flex-1 px-3 py-1 text-sm border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  onKeyPress={(e) => {
                    if (e.key === 'Enter') {
                      e.preventDefault();
                      addCustomVariable();
                    }
                  }}
                />
                <Button
                  type="button"
                  size="sm"
                  onClick={addCustomVariable}
                  disabled={!customVariable}
                >
                  <Plus className="h-4 w-4" />
                </Button>
              </div>
            </div>

            {/* Used Variables */}
            {formData.variables.length > 0 && (
              <div>
                <p className="text-xs text-gray-600 mb-2">Variables in this template:</p>
                <div className="flex flex-wrap gap-2">
                  {formData.variables.map(variable => (
                    <span
                      key={variable}
                      className="inline-flex items-center gap-1 px-3 py-1 text-sm bg-gray-100 text-gray-700 rounded-full"
                    >
                      {`{${variable}}`}
                      <button
                        type="button"
                        onClick={() => removeVariable(variable)}
                        className="text-gray-500 hover:text-red-600"
                      >
                        <X className="h-3 w-3" />
                      </button>
                    </span>
                  ))}
                </div>
              </div>
            )}
          </div>

          {/* Actions */}
          <div className="flex items-center justify-end gap-3 pt-4 border-t">
            <Button
              type="button"
              variant="outline"
              onClick={onClose}
            >
              Cancel
            </Button>
            <Button type="submit">
              {template ? 'Update Template' : 'Create Template'}
            </Button>
          </div>
        </form>
      </div>
    </div>
  );
};
