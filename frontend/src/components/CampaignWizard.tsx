import React, { useState, useEffect } from 'react';
import { Button } from './ui/Button';
import { X, ChevronRight, ChevronLeft, Send, Sparkles, Mail, Users, Calendar } from 'lucide-react';
import { RichTextEditor } from './RichTextEditor';
import { API_URL } from '../lib/api';

interface Lead {
  id: number;
  first_name: string;
  last_name: string;
  email?: string;  // Email is optional
  company: string;
  email_outreach_status?: string;  // Track email outreach status
}

interface EmailTemplate {
  id: number;
  name: string;
  subject: string;
  body: string;
  html_content?: string;
  text_content?: string;
  attachments?: any[];
}

interface CampaignData {
  name: string;
  selectedLeads: number[];
  templateId?: number;
  subject: string;
  body: string;
  scheduledAt?: string;
  sendImmediately: boolean;
}

interface CampaignWizardProps {
  isOpen: boolean;
  onClose: () => void;
  onSave: (campaign: CampaignData) => void;
  preSelectedLeads?: number[];
  organizationId?: number | null;
}

export const CampaignWizard: React.FC<CampaignWizardProps> = ({
  isOpen,
  onClose,
  onSave,
  preSelectedLeads = [],
  organizationId = null
}) => {
  const [currentStep, setCurrentStep] = useState(1);
  const [campaignData, setCampaignData] = useState<CampaignData>({
    name: '',
    selectedLeads: [],
    subject: '',
    body: '',
    sendImmediately: true
  });

  // Sample data - replace with API calls
  const [leads, setLeads] = useState<Lead[]>([]);
  const [templates, setTemplates] = useState<EmailTemplate[]>([]);
  const [loading, setLoading] = useState(false);

  // Initialize with pre-selected leads when wizard opens
  useEffect(() => {
    if (isOpen && preSelectedLeads.length > 0) {
      setCampaignData(prev => ({
        ...prev,
        selectedLeads: preSelectedLeads
      }));
    }
  }, [isOpen, preSelectedLeads]);

  useEffect(() => {
    if (isOpen) {
      // Fetch real leads from API
      const fetchLeads = async () => {
        setLoading(true);
        try {
          const token = localStorage.getItem('access_token') || localStorage.getItem('token');
          // Using API_URL from lib/api
          
          // Only fetch leads that haven't been sent emails yet (NEW or PENDING status)
          const params = new URLSearchParams({
            email_outreach_status: 'new',
          });
          params.append('email_outreach_status', 'pending');
          
          const response = await fetch(`${API_URL}/leads/?${params.toString()}`, {
            headers: { 'Authorization': `Bearer ${token}` }
          });
          
          if (response.ok) {
            const data = await response.json();
            // API returns { leads: [...], total: N, ... }
            const leadsArray = data.leads || [];
            // Map API response to Lead interface
            const fetchedLeads: Lead[] = leadsArray.map((lead: any) => ({
              id: lead.id,
              first_name: lead.first_name,
              last_name: lead.last_name,
              email: lead.email,
              company: lead.company || 'N/A',
              email_outreach_status: lead.email_outreach_status
            }));
            setLeads(fetchedLeads);
          } else {
            console.error('Failed to fetch leads');
          }
        } catch (error) {
          console.error('Error fetching leads:', error);
        } finally {
          setLoading(false);
        }
      };

      // Fetch real email templates from API
      const fetchTemplates = async () => {
        if (!organizationId) {
          console.log('No organization ID, skipping template fetch');
          setTemplates([]);
          return;
        }
        
        try {
          const token = localStorage.getItem('access_token') || localStorage.getItem('token');
          // Using API_URL from lib/api
          
          const response = await fetch(`${API_URL}/email-templates/?organization_id=${organizationId}&is_active=true`, {
            headers: { 'Authorization': `Bearer ${token}` }
          });
          
          if (response.ok) {
            const data = await response.json();
            console.log('📥 Templates fetched from API:', data.templates);
            
            // Map API response to EmailTemplate format
            const fetchedTemplates: EmailTemplate[] = data.templates?.map((template: any) => {
              console.log(`📋 Mapping template "${template.name}":`, {
                html_content: template.html_content,
                text_content: template.text_content,
                attachments: template.attachments
              });
              
              return {
                id: template.id,
                name: template.name,
                subject: template.subject,
                body: template.html_content || template.text_content || '',
                html_content: template.html_content,
                text_content: template.text_content,
                attachments: template.attachments || []
              };
            }) || [];
            
            console.log('✅ Processed templates:', fetchedTemplates);
            setTemplates(fetchedTemplates);
          } else {
            console.error('Failed to fetch templates');
            setTemplates([]); // Set empty array if fetch fails
          }
        } catch (error) {
          console.error('Error fetching templates:', error);
          setTemplates([]); // Set empty array on error
        }
      };

      fetchLeads();
      fetchTemplates();
    }
  }, [isOpen, organizationId]);

  const handleChange = (field: keyof CampaignData, value: any) => {
    setCampaignData(prev => ({ ...prev, [field]: value }));
  };

  const toggleLead = (leadId: number) => {
    const isSelected = campaignData.selectedLeads.includes(leadId);
    if (isSelected) {
      handleChange('selectedLeads', campaignData.selectedLeads.filter(id => id !== leadId));
    } else {
      handleChange('selectedLeads', [...campaignData.selectedLeads, leadId]);
    }
  };

  const selectAllLeads = () => {
    handleChange('selectedLeads', leads.map(l => l.id));
  };

  const deselectAllLeads = () => {
    handleChange('selectedLeads', []);
  };

  const useTemplate = (template: EmailTemplate) => {
    console.log('='.repeat(50));
    console.log('🆕 CODE VERSION: Nov 9, 2025 - 11:25 PM - TEXT TAB FIX');
    console.log('🔍 Using template:', template);
    console.log('📝 HTML content:', template.html_content);
    console.log('📝 HTML content length:', template.html_content?.length || 0);
    console.log('📝 Text content:', template.text_content);
    console.log('📝 Text content length:', template.text_content?.length || 0);
    console.log('📎 Attachments:', template.attachments);
    console.log('📎 Attachments count:', template.attachments?.length || 0);
    
    // Check if HTML content is truly empty (ignoring whitespace and empty tags)
    const isContentEmpty = (html: string | undefined): boolean => {
      if (!html) return true;
      const stripped = html.replace(/<[^>]*>/g, '').trim();
      return stripped.length === 0;
    };
    
    const htmlIsEmpty = isContentEmpty(template.html_content);
    const textIsEmpty = isContentEmpty(template.text_content);
    
    console.log('📝 HTML isEmpty:', htmlIsEmpty);
    console.log('📝 Text isEmpty:', textIsEmpty);
    
    // Use HTML content if it has text, otherwise use text content, fallback to body
    const bodyContent = (!htmlIsEmpty && template.html_content) ? template.html_content :
                       (!textIsEmpty && template.text_content) ? template.text_content :
                       template.body;
    
    console.log('💡 Body content to use:', bodyContent);
    console.log('💡 Body content length:', bodyContent?.length || 0);
    
    handleChange('templateId', template.id);
    handleChange('subject', template.subject);
    handleChange('body', bodyContent);
    
    console.log('✅ Template applied successfully!');
    console.log('✅ Subject set to:', template.subject);
    console.log('✅ Body set to:', bodyContent?.substring(0, 100) + '...');
    console.log('='.repeat(50));
  };

  const handleGenerateWithAI = () => {
    alert('AI email generation will be available once OpenAI API is configured.\n\nThis will generate a personalized email based on:\n- Selected leads\n- Campaign goal\n- Your company info (SICS Digital Agency)');
  };

  const handleNext = () => {
    console.log('handleNext called', { currentStep, canProceedStep1, canProceedStep2, campaignData });
    if (currentStep < 3) {
      setCurrentStep(currentStep + 1);
    }
  };

  const handleBack = () => {
    if (currentStep > 1) {
      setCurrentStep(currentStep - 1);
    }
  };

  const handleSubmit = () => {
    onSave(campaignData);
    onClose();
    // Reset
    setCampaignData({
      name: '',
      selectedLeads: [],
      subject: '',
      body: '',
      sendImmediately: true
    });
    setCurrentStep(1);
  };

  const canProceedStep1 = campaignData.name.trim().length > 0 && campaignData.selectedLeads.length > 0;
  const canProceedStep2 = campaignData.subject.trim().length > 0 && campaignData.body.trim().length > 0;

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
      <div className="bg-white rounded-lg max-w-5xl w-full max-h-[90vh] overflow-y-auto">
        {/* Header */}
        <div className="sticky top-0 bg-white border-b border-gray-200 px-6 py-4">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-2xl font-bold text-gray-900">Create Email Campaign</h2>
            <button
              onClick={onClose}
              className="text-gray-400 hover:text-gray-600 transition-colors"
            >
              <X className="h-6 w-6" />
            </button>
          </div>

          {/* Progress Steps */}
          <div className="flex items-center justify-between">
            {[1, 2, 3].map((step) => (
              <div key={step} className="flex items-center flex-1">
                <div className={`flex items-center ${step < 3 ? 'flex-1' : ''}`}>
                  <div className={`flex items-center justify-center w-10 h-10 rounded-full ${
                    currentStep >= step ? 'bg-blue-600 text-white' : 'bg-gray-200 text-gray-600'
                  }`}>
                    {step}
                  </div>
                  <div className="ml-3">
                    <p className={`text-sm font-medium ${
                      currentStep >= step ? 'text-gray-900' : 'text-gray-500'
                    }`}>
                      {step === 1 && 'Campaign & Leads'}
                      {step === 2 && 'Email Content'}
                      {step === 3 && 'Review & Send'}
                    </p>
                  </div>
                </div>
                {step < 3 && (
                  <ChevronRight className="h-5 w-5 text-gray-400 mx-4" />
                )}
              </div>
            ))}
          </div>
        </div>

        {/* Content */}
        <div className="p-6">
          {/* Step 1: Campaign Name & Select Leads */}
          {currentStep === 1 && (
            <div className="space-y-6">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Campaign Name *
                </label>
                <input
                  type="text"
                  required
                  value={campaignData.name}
                  onChange={(e) => handleChange('name', e.target.value)}
                  placeholder="e.g., Q4 Tech Companies Outreach"
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                />
              </div>

              <div>
                {/* Info about filtered leads */}
                <div className="mb-4 p-3 bg-blue-50 border border-blue-200 rounded-lg">
                  <p className="text-sm text-blue-800 font-medium mb-1">📧 Smart Lead Filtering</p>
                  <p className="text-sm text-blue-700">
                    Only showing leads that haven't received emails yet (status: "New" or "Pending"). 
                    This prevents duplicate emails to the same recipients.
                  </p>
                </div>

                <div className="flex items-center justify-between mb-3">
                  <label className="block text-sm font-medium text-gray-700">
                    Select Recipients * ({campaignData.selectedLeads.length} selected)
                  </label>
                  <div className="flex gap-2">
                    <Button
                      type="button"
                      variant="outline"
                      size="sm"
                      onClick={selectAllLeads}
                    >
                      Select All
                    </Button>
                    <Button
                      type="button"
                      variant="outline"
                      size="sm"
                      onClick={deselectAllLeads}
                    >
                      Deselect All
                    </Button>
                  </div>
                </div>

                {/* Email Status Summary */}
                {leads.length > 0 && (() => {
                  const leadsWithEmail = leads.filter(l => l.email).length;
                  const leadsWithoutEmail = leads.length - leadsWithEmail;
                  const selectedWithEmail = leads.filter(l => campaignData.selectedLeads.includes(l.id) && l.email).length;
                  const selectedWithoutEmail = leads.filter(l => campaignData.selectedLeads.includes(l.id) && !l.email).length;
                  
                  return (
                    <div className="mb-3 p-3 bg-blue-50 border border-blue-200 rounded-lg">
                      <p className="text-sm text-gray-700 mb-1">
                        <strong>{leads.length} total leads:</strong> {leadsWithEmail} with email, {leadsWithoutEmail} without email
                      </p>
                      {campaignData.selectedLeads.length > 0 && (
                        <p className="text-sm text-gray-700">
                          <strong>Selected:</strong> {selectedWithEmail} will receive email
                          {selectedWithoutEmail > 0 && (
                            <span className="text-orange-600 font-medium"> • {selectedWithoutEmail} will be skipped (no email)</span>
                          )}
                        </p>
                      )}
                    </div>
                  );
                })()}

                <div className="border border-gray-300 rounded-lg max-h-96 overflow-y-auto">
                  {leads.map((lead) => (
                    <label
                      key={lead.id}
                      className="flex items-center p-4 hover:bg-gray-50 cursor-pointer border-b last:border-b-0"
                    >
                      <input
                        type="checkbox"
                        checked={campaignData.selectedLeads.includes(lead.id)}
                        onChange={() => toggleLead(lead.id)}
                        className="h-4 w-4 text-blue-600 rounded focus:ring-blue-500"
                      />
                      <div className="ml-3 flex-1">
                        <p className="text-sm font-medium text-gray-900">
                          {lead.first_name} {lead.last_name}
                        </p>
                        {lead.email ? (
                          <p className="text-sm text-gray-600 flex items-center gap-1">
                            <span className="text-green-600">✓</span> {lead.email}
                          </p>
                        ) : (
                          <p className="text-sm text-orange-600 flex items-center gap-1">
                            <span>⚠</span> No email - will be skipped
                          </p>
                        )}
                        <div className="flex items-center justify-between">
                          <p className="text-xs text-gray-500">{lead.company}</p>
                          {lead.email_outreach_status && (
                            <span className={`px-2 py-1 text-xs font-medium rounded-full ${
                              lead.email_outreach_status === 'new' 
                                ? 'bg-green-100 text-green-800' 
                                : lead.email_outreach_status === 'pending'
                                ? 'bg-amber-100 text-amber-800'
                                : 'bg-gray-100 text-gray-800'
                            }`}>
                              {lead.email_outreach_status}
                            </span>
                          )}
                        </div>
                      </div>
                    </label>
                  ))}
                </div>
              </div>
            </div>
          )}

          {/* Step 2: Email Content */}
          {currentStep === 2 && (
            <div className="space-y-6">
              {/* Template Selection */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-3">
                  Choose a Template (Optional)
                </label>
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  {templates.map((template) => (
                    <button
                      key={template.id}
                      type="button"
                      onClick={() => useTemplate(template)}
                      className={`p-4 border-2 rounded-lg text-left hover:border-blue-500 transition-colors ${
                        campaignData.templateId === template.id ? 'border-blue-500 bg-blue-50' : 'border-gray-200'
                      }`}
                    >
                      <p className="font-medium text-gray-900 mb-1">{template.name}</p>
                      <p className="text-sm text-gray-600 truncate">{template.subject}</p>
                    </button>
                  ))}
                </div>
              </div>

              <div className="border-t pt-6">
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
                    <Sparkles className="h-4 w-4" />
                    Generate with AI
                  </Button>
                </div>
                <input
                  type="text"
                  required
                  value={campaignData.subject}
                  onChange={(e) => handleChange('subject', e.target.value)}
                  placeholder="e.g., Transform your business with digital marketing"
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Email Body *
                </label>
                <RichTextEditor
                  content={campaignData.body}
                  onChange={(html) => handleChange('body', html)}
                  placeholder="Hi {{ first_name }},&#10;&#10;I hope this email finds you well...&#10;&#10;Best regards,&#10;{{ sender_full_name }}"
                />
                <p className="text-xs text-gray-500 mt-1">
                  Use {'{{ first_name }}'}, {'{{ last_name }}'}, {'{{ company }}'} for personalization
                </p>
              </div>

              {/* Template Attachments Info */}
              {campaignData.templateId && templates.find(t => t.id === campaignData.templateId)?.attachments && templates.find(t => t.id === campaignData.templateId)!.attachments!.length > 0 && (
                <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
                  <h4 className="text-sm font-medium text-blue-900 mb-2">📎 Template Attachments</h4>
                  <p className="text-xs text-blue-700 mb-2">The following files will be included with every email:</p>
                  <div className="space-y-1">
                    {templates.find(t => t.id === campaignData.templateId)!.attachments!.map((attachment: any, index: number) => (
                      <div key={index} className="flex items-center gap-2 text-sm text-blue-800">
                        <span>📄</span>
                        <span>{attachment.filename}</span>
                        <span className="text-xs text-blue-600">({(attachment.size / 1024).toFixed(1)} KB)</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}

          {/* Step 3: Review & Schedule */}
          {currentStep === 3 && (
            <div className="space-y-6">
              {/* Campaign Summary */}
              <div className="bg-blue-50 border border-blue-200 rounded-lg p-6">
                <h3 className="text-lg font-semibold text-gray-900 mb-4">Campaign Summary</h3>
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <p className="text-sm text-gray-600">Campaign Name</p>
                    <p className="font-medium text-gray-900">{campaignData.name}</p>
                  </div>
                  <div>
                    <p className="text-sm text-gray-600">Recipients</p>
                    <p className="font-medium text-gray-900">{campaignData.selectedLeads.length} leads</p>
                  </div>
                  <div className="col-span-2">
                    <p className="text-sm text-gray-600">Subject</p>
                    <p className="font-medium text-gray-900">{campaignData.subject}</p>
                  </div>
                </div>
              </div>

              {/* Email Preview */}
              <div>
                <h3 className="text-lg font-semibold text-gray-900 mb-3">Email Preview</h3>
                <div className="border border-gray-300 rounded-lg p-6 bg-white">
                  <div className="mb-4 pb-4 border-b">
                    <p className="text-sm text-gray-600">Subject:</p>
                    <p className="font-medium text-gray-900">{campaignData.subject}</p>
                  </div>
                  <div 
                    className="text-sm text-gray-700"
                    style={{
                      lineHeight: '1.6',
                      whiteSpace: 'pre-wrap'
                    }}
                  >
                    <style>{`
                      .email-preview-content ul {
                        list-style-type: disc;
                        margin-left: 1.5rem;
                        margin-bottom: 1rem;
                      }
                      .email-preview-content ol {
                        list-style-type: decimal;
                        margin-left: 1.5rem;
                        margin-bottom: 1rem;
                      }
                      .email-preview-content li {
                        margin-bottom: 0.25rem;
                      }
                      .email-preview-content p {
                        margin-bottom: 1rem;
                      }
                      .email-preview-content strong {
                        font-weight: 600;
                      }
                      .email-preview-content em {
                        font-style: italic;
                      }
                      .email-preview-content u {
                        text-decoration: underline;
                      }
                      .email-preview-content a {
                        color: #2563eb;
                        text-decoration: underline;
                      }
                      .email-preview-content h1 {
                        font-size: 1.5rem;
                        font-weight: 700;
                        margin-bottom: 1rem;
                      }
                      .email-preview-content h2 {
                        font-size: 1.25rem;
                        font-weight: 600;
                        margin-bottom: 0.75rem;
                      }
                    `}</style>
                    <div 
                      className="email-preview-content"
                      dangerouslySetInnerHTML={{ __html: campaignData.body }}
                    />
                  </div>
                </div>
                <p className="text-xs text-gray-500 mt-2">
                  Variables like {'{{ first_name }}'} will be replaced with actual lead data
                </p>
              </div>

              {/* Scheduling */}
              <div>
                <h3 className="text-lg font-semibold text-gray-900 mb-3">Schedule</h3>
                <div className="space-y-3">
                  <label className="flex items-center">
                    <input
                      type="radio"
                      checked={campaignData.sendImmediately}
                      onChange={() => handleChange('sendImmediately', true)}
                      className="h-4 w-4 text-blue-600 focus:ring-blue-500"
                    />
                    <span className="ml-3 text-sm text-gray-700">Send immediately</span>
                  </label>
                  <label className="flex items-center">
                    <input
                      type="radio"
                      checked={!campaignData.sendImmediately}
                      onChange={() => handleChange('sendImmediately', false)}
                      className="h-4 w-4 text-blue-600 focus:ring-blue-500"
                    />
                    <span className="ml-3 text-sm text-gray-700">Schedule for later</span>
                  </label>

                  {!campaignData.sendImmediately && (
                    <div className="ml-7">
                      <input
                        type="datetime-local"
                        value={campaignData.scheduledAt || ''}
                        onChange={(e) => handleChange('scheduledAt', e.target.value)}
                        className="px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                      />
                    </div>
                  )}
                </div>
              </div>
            </div>
          )}
        </div>

        {/* Footer Actions */}
        <div className="sticky bottom-0 bg-gray-50 border-t border-gray-200 px-6 py-4 flex items-center justify-between">
          <div>
            {currentStep > 1 && (
              <Button
                type="button"
                variant="outline"
                onClick={handleBack}
              >
                <ChevronLeft className="h-4 w-4 mr-1" />
                Back
              </Button>
            )}
          </div>

          <div className="flex items-center gap-3">
            <Button
              type="button"
              variant="outline"
              onClick={onClose}
            >
              Cancel
            </Button>

            <div className="flex flex-col items-end gap-2">
              {currentStep < 3 ? (
                <>
                  <Button
                    type="button"
                    onClick={handleNext}
                    disabled={currentStep === 1 ? !canProceedStep1 : !canProceedStep2}
                  >
                    Next
                    <ChevronRight className="h-4 w-4 ml-1" />
                  </Button>
                  {currentStep === 1 && !canProceedStep1 && (
                    <p className="text-xs text-gray-500">
                      {!campaignData.name.trim() && 'Enter campaign name. '}
                      {campaignData.selectedLeads.length === 0 && 'Select at least one recipient.'}
                    </p>
                  )}
                  {currentStep === 2 && !canProceedStep2 && (
                    <p className="text-xs text-gray-500">
                      {!campaignData.subject.trim() && 'Enter subject line. '}
                      {!campaignData.body.trim() && 'Enter email content.'}
                    </p>
                  )}
                </>
              ) : (
                <Button
                  type="button"
                  onClick={handleSubmit}
                  className="flex items-center gap-2"
                >
                  <Send className="h-4 w-4" />
                  {campaignData.sendImmediately ? 'Send Campaign' : 'Schedule Campaign'}
                </Button>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
