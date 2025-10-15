import React, { useEffect, useState } from 'react';
import { DashboardLayout } from '../components/layout/DashboardLayout';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../components/ui/Card';
import { Button } from '../components/ui/Button';
import { TemplateModal } from '../components/TemplateModal';
import { templateApi, EmailTemplate } from '../services/templateApi';
import { organizationsAPI, Organization } from '../lib/api';
import { Mail, Plus, Edit, Trash2, Copy, Eye, Search, Filter, AlertCircle } from 'lucide-react';

export const Templates: React.FC = () => {
  const [templates, setTemplates] = useState<EmailTemplate[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [selectedTemplate, setSelectedTemplate] = useState<EmailTemplate | null>(null);
  const [searchQuery, setSearchQuery] = useState('');
  const [categoryFilter, setCategoryFilter] = useState('all');
  const [organizationId, setOrganizationId] = useState<number | null>(null);

  // Fetch organization ID first
  useEffect(() => {
    const fetchOrganization = async () => {
      try {
        const response = await organizationsAPI.list();
        const orgs = response.data;
        if (orgs && orgs.length > 0) {
          setOrganizationId(orgs[0].id);
        } else {
          setError('No organization found. Please create an organization first.');
        }
      } catch (err: any) {
        console.error('Error fetching organization:', err);
        setError('Failed to load organization');
      }
    };
    fetchOrganization();
  }, []);

  // Fetch templates from API
  const fetchTemplates = async () => {
    if (!organizationId) return;
    
    try {
      setLoading(true);
      setError(null);
      const response = await templateApi.getTemplates({
        organization_id: organizationId,
        category: categoryFilter !== 'all' ? categoryFilter : undefined,
        search: searchQuery || undefined
      });
      // Backend returns { templates: [], total, page, pages }
      setTemplates(response.data.templates || []);
    } catch (err: any) {
      console.error('Error fetching templates:', err);
      setError(err.response?.data?.detail || 'Failed to load templates');
      // Set empty array on error to prevent blank screen
      setTemplates([]);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (organizationId) {
      fetchTemplates();
    }
  }, [organizationId]);

  const categories = [
    { value: 'all', label: 'All Templates' },
    { value: 'cold_outreach', label: 'Cold Outreach' },
    { value: 'follow_up', label: 'Follow-up' },
    { value: 'meeting', label: 'Meeting Request' },
    { value: 'nurture', label: 'Nurture' }
  ];

  const filteredTemplates = templates.filter(template => {
    const matchesSearch = template.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
                         template.subject.toLowerCase().includes(searchQuery.toLowerCase());
    const matchesCategory = categoryFilter === 'all' || template.category === categoryFilter;
    return matchesSearch && matchesCategory;
  });

  const handleCreateTemplate = () => {
    setSelectedTemplate(null);
    setShowCreateModal(true);
  };

  const handleEditTemplate = (template: EmailTemplate) => {
    setSelectedTemplate(template);
    setShowCreateModal(true);
  };

  const handleDeleteTemplate = async (id: number) => {
    if (window.confirm('Are you sure you want to delete this template?')) {
      try {
        await templateApi.deleteTemplate(id);
        setTemplates(templates.filter(t => t.id !== id));
      } catch (err: any) {
        console.error('Error deleting template:', err);
        alert(err.response?.data?.detail || 'Failed to delete template');
      }
    }
  };

  const handleDuplicateTemplate = async (template: EmailTemplate) => {
    try {
      const response = await templateApi.duplicateTemplate(template.id);
      setTemplates([response.data, ...templates]);
    } catch (err: any) {
      console.error('Error duplicating template:', err);
      alert(err.response?.data?.detail || 'Failed to duplicate template');
    }
  };

  const handleSaveTemplate = async (templateData: any) => {
    try {
      if (selectedTemplate) {
        // Update existing template
        const response = await templateApi.updateTemplate(selectedTemplate.id, templateData);
        setTemplates(templates.map(t => 
          t.id === selectedTemplate.id ? response.data : t
        ));
      } else {
        // Create new template
        const response = await templateApi.createTemplate(templateData);
        setTemplates([response.data, ...templates]);
      }
    } catch (err: any) {
      console.error('Error saving template:', err);
      alert(err.response?.data?.detail || 'Failed to save template');
      throw err; // Re-throw to prevent modal from closing
    }
  };

  return (
    <DashboardLayout>
      <div className="space-y-6">
        {/* Header */}
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">Email Templates</h1>
            <p className="text-gray-600 mt-1">
              Create and manage reusable email templates for your campaigns
            </p>
          </div>
          <Button onClick={handleCreateTemplate} className="flex items-center gap-2">
            <Plus className="h-4 w-4" />
            Create Template
          </Button>
        </div>

        {/* Stats Cards */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <Card>
            <CardContent className="pt-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-gray-600">Total Templates</p>
                  <p className="text-2xl font-bold text-gray-900">{templates.length}</p>
                </div>
                <Mail className="h-8 w-8 text-blue-600" />
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardContent className="pt-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-gray-600">Cold Outreach</p>
                  <p className="text-2xl font-bold text-gray-900">
                    {templates.filter(t => t.category === 'cold_outreach').length}
                  </p>
                </div>
                <Mail className="h-8 w-8 text-green-600" />
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardContent className="pt-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-gray-600">Follow-ups</p>
                  <p className="text-2xl font-bold text-gray-900">
                    {templates.filter(t => t.category === 'follow_up').length}
                  </p>
                </div>
                <Mail className="h-8 w-8 text-purple-600" />
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardContent className="pt-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-gray-600">Meeting Requests</p>
                  <p className="text-2xl font-bold text-gray-900">
                    {templates.filter(t => t.category === 'meeting').length}
                  </p>
                </div>
                <Mail className="h-8 w-8 text-orange-600" />
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Filters */}
        <Card>
          <CardContent className="pt-6">
            <div className="flex flex-col md:flex-row gap-4">
              {/* Search */}
              <div className="flex-1 relative">
                <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
                <input
                  type="text"
                  placeholder="Search templates..."
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                />
              </div>

              {/* Category Filter */}
              <div className="relative">
                <Filter className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
                <select
                  value={categoryFilter}
                  onChange={(e) => setCategoryFilter(e.target.value)}
                  className="pl-10 pr-8 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent appearance-none bg-white"
                >
                  {categories.map(cat => (
                    <option key={cat.value} value={cat.value}>{cat.label}</option>
                  ))}
                </select>
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Error Display */}
        {error && (
          <Card className="border-red-200 bg-red-50">
            <CardContent className="pt-6">
              <div className="flex items-center gap-3">
                <AlertCircle className="h-5 w-5 text-red-600" />
                <div className="flex-1">
                  <p className="text-sm font-medium text-red-900">Error loading templates</p>
                  <p className="text-sm text-red-700">{error}</p>
                </div>
                <Button variant="outline" size="sm" onClick={fetchTemplates}>
                  Retry
                </Button>
              </div>
            </CardContent>
          </Card>
        )}

        {/* Templates Grid */}
        {loading ? (
          <div className="text-center py-12">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto"></div>
            <p className="text-gray-600 mt-4">Loading templates...</p>
          </div>
        ) : !error && filteredTemplates.length === 0 ? (
          <Card>
            <CardContent className="py-12 text-center">
              <Mail className="h-12 w-12 text-gray-400 mx-auto mb-4" />
              <h3 className="text-lg font-semibold text-gray-900 mb-2">No templates found</h3>
              <p className="text-gray-600 mb-4">
                {searchQuery || categoryFilter !== 'all' 
                  ? 'Try adjusting your filters' 
                  : 'Get started by creating your first email template'}
              </p>
              {!searchQuery && categoryFilter === 'all' && (
                <Button onClick={handleCreateTemplate}>
                  <Plus className="h-4 w-4 mr-2" />
                  Create Your First Template
                </Button>
              )}
            </CardContent>
          </Card>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {filteredTemplates.map(template => (
              <Card key={template.id} className="hover:shadow-lg transition-shadow">
                <CardHeader>
                  <div className="flex items-start justify-between">
                    <div className="flex-1">
                      <CardTitle className="text-lg">{template.name}</CardTitle>
                      <CardDescription className="mt-1">
                        <span className="inline-block px-2 py-1 text-xs rounded-full bg-blue-100 text-blue-800">
                          {template.category.replace('_', ' ')}
                        </span>
                      </CardDescription>
                    </div>
                  </div>
                </CardHeader>
                <CardContent>
                  <div className="space-y-3">
                    {/* Subject Preview */}
                    <div>
                      <p className="text-xs text-gray-500 mb-1">Subject:</p>
                      <p className="text-sm font-medium text-gray-900 truncate">
                        {template.subject}
                      </p>
                    </div>

                    {/* Body Preview */}
                    <div>
                      <p className="text-xs text-gray-500 mb-1">Preview:</p>
                      <p className="text-sm text-gray-700 line-clamp-3">
                        {template.body}
                      </p>
                    </div>

                    {/* Variables */}
                    {template.variables.length > 0 && (
                      <div>
                        <p className="text-xs text-gray-500 mb-1">Variables:</p>
                        <div className="flex flex-wrap gap-1">
                          {template.variables.map(variable => (
                            <span
                              key={variable}
                              className="inline-block px-2 py-0.5 text-xs rounded bg-gray-100 text-gray-700"
                            >
                              {`{${variable}}`}
                            </span>
                          ))}
                        </div>
                      </div>
                    )}

                    {/* Actions */}
                    <div className="flex items-center gap-2 pt-3 border-t">
                      <Button
                        variant="outline"
                        size="sm"
                        onClick={() => handleEditTemplate(template)}
                        className="flex-1"
                      >
                        <Edit className="h-3 w-3 mr-1" />
                        Edit
                      </Button>
                      <Button
                        variant="outline"
                        size="sm"
                        onClick={() => handleDuplicateTemplate(template)}
                      >
                        <Copy className="h-3 w-3" />
                      </Button>
                      <Button
                        variant="outline"
                        size="sm"
                        onClick={() => handleDeleteTemplate(template.id)}
                        className="text-red-600 hover:text-red-700"
                      >
                        <Trash2 className="h-3 w-3" />
                      </Button>
                    </div>
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        )}

        {/* Template Creation/Edit Modal */}
        <TemplateModal
          isOpen={showCreateModal}
          onClose={() => {
            setShowCreateModal(false);
            setSelectedTemplate(null);
          }}
          onSave={handleSaveTemplate}
          template={selectedTemplate}
        />
      </div>
    </DashboardLayout>
  );
};
