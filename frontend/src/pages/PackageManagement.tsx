import React, { useEffect, useState } from 'react';
import { DashboardLayout } from '../components/layout/DashboardLayout';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '../components/ui/Card';
import { Button } from '../components/ui/Button';
import { Package, Plus, Edit, Trash2, Check, X, Archive, Eye, EyeOff } from 'lucide-react';

interface PackageData {
  id: number;
  name: string;
  display_name: string;
  description: string;
  price_monthly: number;
  price_yearly: number;
  is_trial: boolean;
  trial_duration_days: number;
  scraping_platforms: {
    google_maps: boolean;
    linkedin: boolean;
    facebook: boolean;
  };
  quotas: {
    lead_generation_limit: number;
    email_sending_limit: number;
    team_members_limit: number;
    campaigns_limit: number;
  };
  ai_features: {
    email_generation: boolean;
    response_analysis: boolean;
    lead_scoring: boolean;
  };
  advanced_features: {
    api_access: boolean;
    webhooks: boolean;
    custom_integrations: boolean;
    priority_support: boolean;
    dedicated_account_manager: boolean;
    white_label_options: boolean;
  };
  is_active: boolean;
}

export const PackageManagement: React.FC = () => {
  const [packages, setPackages] = useState<PackageData[]>([]);
  const [loading, setLoading] = useState(true);
  const [showArchived, setShowArchived] = useState(false);
  const [editingPackage, setEditingPackage] = useState<PackageData | null>(null);
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [newPackage, setNewPackage] = useState<PackageData>({
    id: 0,
    name: '',
    display_name: '',
    description: '',
    price_monthly: 0,
    price_yearly: 0,
    is_trial: false,
    trial_duration_days: 14,
    scraping_platforms: {
      google_maps: false,
      linkedin: false,
      facebook: false
    },
    quotas: {
      lead_generation_limit: 1000,
      email_sending_limit: 1000,
      team_members_limit: 1,
      campaigns_limit: 5
    },
    ai_features: {
      email_generation: true,
      response_analysis: true,
      lead_scoring: true
    },
    advanced_features: {
      api_access: false,
      webhooks: false,
      custom_integrations: false,
      priority_support: false,
      dedicated_account_manager: false,
      white_label_options: false
    },
    is_active: true
  });

  useEffect(() => {
    fetchPackages();
  }, []);

  const fetchPackages = async () => {
    try {
      const token = localStorage.getItem('access_token') || localStorage.getItem('token');
      const apiBaseUrl = import.meta.env.VITE_API_URL || 'http://localhost:8000';
      
      // Fetch all packages including archived ones
      // Frontend will handle filtering based on showArchived state
      const response = await fetch(`${apiBaseUrl}/api/v1/super-admin/packages?include_inactive=true`, {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      
      if (response.ok) {
        const data = await response.json();
        setPackages(data.packages || []);
      }
    } catch (error) {
      console.error('Error fetching packages:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleEdit = (pkg: PackageData) => {
    setEditingPackage(pkg);
  };

  const handleCloseEdit = () => {
    setEditingPackage(null);
  };

  const handleSaveEdit = async () => {
    if (!editingPackage) return;
    
    try {
      const token = localStorage.getItem('access_token') || localStorage.getItem('token');
      const apiBaseUrl = import.meta.env.VITE_API_URL || 'http://localhost:8000';
      
      // Transform nested structure to flat structure for backend
      const payload = {
        display_name: editingPackage.display_name,
        description: editingPackage.description,
        price_monthly: editingPackage.price_monthly,
        price_yearly: editingPackage.price_yearly,
        is_trial: editingPackage.is_trial,
        trial_duration_days: editingPackage.trial_duration_days,
        allow_google_maps: editingPackage.scraping_platforms.google_maps,
        allow_linkedin: editingPackage.scraping_platforms.linkedin,
        allow_facebook: editingPackage.scraping_platforms.facebook,
        lead_generation_limit: editingPackage.quotas.lead_generation_limit,
        email_sending_limit: editingPackage.quotas.email_sending_limit,
        team_members_limit: editingPackage.quotas.team_members_limit,
        campaigns_limit: editingPackage.quotas.campaigns_limit,
        ai_email_generation: editingPackage.ai_features.email_generation,
        ai_response_analysis: editingPackage.ai_features.response_analysis,
        ai_lead_scoring: editingPackage.ai_features.lead_scoring,
        allow_api_access: editingPackage.advanced_features.api_access,
        allow_webhooks: editingPackage.advanced_features.webhooks,
        allow_custom_integrations: editingPackage.advanced_features.custom_integrations,
        priority_support: editingPackage.advanced_features.priority_support,
        dedicated_account_manager: editingPackage.advanced_features.dedicated_account_manager,
        white_label_options: editingPackage.advanced_features.white_label_options,
        is_active: editingPackage.is_active
      };

      const response = await fetch(`${apiBaseUrl}/api/v1/super-admin/packages/${editingPackage.id}`, {
        method: 'PUT',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(payload)
      });

      if (response.ok) {
        alert('Package updated successfully!');
        fetchPackages();
        setEditingPackage(null);
      } else {
        const error = await response.json();
        alert(error.detail || 'Failed to update package');
      }
    } catch (error) {
      console.error('Error updating package:', error);
      alert('Error updating package');
    }
  };

  const handleDelete = async (pkg: PackageData) => {
    if (!confirm(`Are you sure you want to delete ${pkg.display_name}?`)) return;
    
    try {
      const token = localStorage.getItem('access_token') || localStorage.getItem('token');
      const apiBaseUrl = import.meta.env.VITE_API_URL || 'http://localhost:8000';
      const response = await fetch(`${apiBaseUrl}/api/v1/super-admin/packages/${pkg.id}`, {
        method: 'DELETE',
        headers: { 'Authorization': `Bearer ${token}` }
      });

      if (response.ok) {
        alert('Package deleted successfully!');
        fetchPackages();
      } else {
        const error = await response.json();
        alert(error.detail || 'Failed to delete package');
      }
    } catch (error) {
      console.error('Error deleting package:', error);
      alert('Error deleting package');
    }
  };

  const handleToggleActive = async (pkg: PackageData) => {
    const action = pkg.is_active ? 'archive' : 'activate';
    if (!confirm(`Are you sure you want to ${action} ${pkg.display_name}?`)) return;
    
    try {
      const token = localStorage.getItem('access_token') || localStorage.getItem('token');
      const apiBaseUrl = import.meta.env.VITE_API_URL || 'http://localhost:8000';
      const response = await fetch(`${apiBaseUrl}/api/v1/super-admin/packages/${pkg.id}`, {
        method: 'PUT',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          is_active: !pkg.is_active
        })
      });

      if (response.ok) {
        alert(`Package ${action}d successfully!`);
        fetchPackages();
      } else {
        const error = await response.json();
        alert(error.detail || `Failed to ${action} package`);
      }
    } catch (error) {
      console.error(`Error ${action}ing package:`, error);
      alert(`Error ${action}ing package`);
    }
  };

  const handleCreatePackage = async () => {
    if (!newPackage.name || !newPackage.display_name) {
      alert('Please enter package name and display name');
      return;
    }

    try {
      const token = localStorage.getItem('access_token') || localStorage.getItem('token');
      const apiBaseUrl = import.meta.env.VITE_API_URL || 'http://localhost:8000';
      
      const payload = {
        name: newPackage.name,
        display_name: newPackage.display_name,
        description: newPackage.description,
        price_monthly: newPackage.price_monthly,
        price_yearly: newPackage.price_yearly,
        is_trial: newPackage.is_trial,
        trial_duration_days: newPackage.trial_duration_days,
        allow_google_maps: newPackage.scraping_platforms.google_maps,
        allow_linkedin: newPackage.scraping_platforms.linkedin,
        allow_facebook: newPackage.scraping_platforms.facebook,
        lead_generation_limit: newPackage.quotas.lead_generation_limit,
        email_sending_limit: newPackage.quotas.email_sending_limit,
        team_members_limit: newPackage.quotas.team_members_limit,
        campaigns_limit: newPackage.quotas.campaigns_limit,
        ai_email_generation: newPackage.ai_features.email_generation,
        ai_response_analysis: newPackage.ai_features.response_analysis,
        ai_lead_scoring: newPackage.ai_features.lead_scoring,
        allow_api_access: newPackage.advanced_features.api_access,
        allow_webhooks: newPackage.advanced_features.webhooks,
        allow_custom_integrations: newPackage.advanced_features.custom_integrations,
        priority_support: newPackage.advanced_features.priority_support,
        dedicated_account_manager: newPackage.advanced_features.dedicated_account_manager,
        white_label_options: newPackage.advanced_features.white_label_options,
        is_default: false
      };

      const response = await fetch(`${apiBaseUrl}/api/v1/super-admin/packages`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(payload)
      });

      if (response.ok) {
        const result = await response.json();
        alert('Package created successfully!');
        
        // Add new package to state immediately
        if (result.package) {
          setPackages(prev => [...prev, result.package]);
        }
        
        setShowCreateModal(false);
        // Reset form
        setNewPackage({
          id: 0,
          name: '',
          display_name: '',
          description: '',
          price_monthly: 0,
          price_yearly: 0,
          is_trial: false,
          trial_duration_days: 14,
          scraping_platforms: {
            google_maps: false,
            linkedin: false,
            facebook: false
          },
          quotas: {
            lead_generation_limit: 1000,
            email_sending_limit: 1000,
            team_members_limit: 1,
            campaigns_limit: 5
          },
          ai_features: {
            email_generation: true,
            response_analysis: true,
            lead_scoring: true
          },
          advanced_features: {
            api_access: false,
            webhooks: false,
            custom_integrations: false,
            priority_support: false,
            dedicated_account_manager: false,
            white_label_options: false
          },
          is_active: true
        });
        
        // Optional: Still fetch to ensure sync with backend
        fetchPackages();
      } else {
        const error = await response.json();
        alert(error.detail || 'Failed to create package');
      }
    } catch (error) {
      console.error('Error creating package:', error);
      alert('Error creating package');
    }
  };

  return (
    <DashboardLayout>
      <div className="p-8">
        <div className="flex justify-between items-center mb-6">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">Package Management</h1>
            <p className="text-gray-600 mt-1">Manage subscription packages and pricing</p>
          </div>
          <div className="flex gap-3">
            <Button 
              variant="outline"
              className="flex items-center gap-2"
              onClick={() => setShowArchived(!showArchived)}
            >
              {showArchived ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
              {showArchived ? 'Hide Archived' : 'Show Archived'}
            </Button>
            <Button 
              className="flex items-center gap-2"
              onClick={() => setShowCreateModal(true)}
            >
              <Plus className="h-4 w-4" />
              Create Package
            </Button>
          </div>
        </div>

        {loading ? (
          <div className="text-center py-12">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary mx-auto"></div>
            <p className="mt-4 text-gray-600">Loading packages...</p>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {packages.filter(pkg => showArchived || pkg.is_active).map((pkg) => (
              <Card key={pkg.id} className={`relative ${!pkg.is_active ? 'opacity-75' : ''}`}>
                <CardHeader>
                  <div className="flex justify-between items-start">
                    <div>
                      <CardTitle className="flex items-center gap-2">
                        <Package className="h-5 w-5" />
                        {pkg.display_name}
                        {!pkg.is_active && (
                          <span className="text-xs text-gray-500">(Archived)</span>
                        )}
                      </CardTitle>
                      <CardDescription>{pkg.description}</CardDescription>
                    </div>
                    <div className="flex gap-2">
                      {pkg.is_trial && (
                        <span className="bg-blue-100 text-blue-800 text-xs px-2 py-1 rounded">
                          Trial
                        </span>
                      )}
                      {!pkg.is_active && (
                        <span className="bg-gray-100 text-gray-600 text-xs px-2 py-1 rounded flex items-center gap-1">
                          <Archive className="h-3 w-3" /> Archived
                        </span>
                      )}
                    </div>
                  </div>
                </CardHeader>
                <CardContent>
                  <div className="space-y-4">
                    {/* Pricing */}
                    <div>
                      <h4 className="font-semibold text-sm text-gray-700 mb-2">Pricing</h4>
                      <div className="flex gap-4">
                        <div>
                          <p className="text-2xl font-bold text-gray-900">
                            ${pkg.price_monthly}
                          </p>
                          <p className="text-xs text-gray-600">per month</p>
                        </div>
                        <div>
                          <p className="text-2xl font-bold text-gray-900">
                            ${pkg.price_yearly}
                          </p>
                          <p className="text-xs text-gray-600">per year</p>
                        </div>
                      </div>
                    </div>

                    {/* Platforms */}
                    <div>
                      <h4 className="font-semibold text-sm text-gray-700 mb-2">Platforms</h4>
                      <div className="flex flex-wrap gap-2">
                        {pkg.scraping_platforms.google_maps && (
                          <span className="bg-green-100 text-green-800 text-xs px-2 py-1 rounded flex items-center gap-1">
                            <Check className="h-3 w-3" /> Google Maps
                          </span>
                        )}
                        {pkg.scraping_platforms.linkedin && (
                          <span className="bg-green-100 text-green-800 text-xs px-2 py-1 rounded flex items-center gap-1">
                            <Check className="h-3 w-3" /> LinkedIn
                          </span>
                        )}
                        {pkg.scraping_platforms.facebook && (
                          <span className="bg-green-100 text-green-800 text-xs px-2 py-1 rounded flex items-center gap-1">
                            <Check className="h-3 w-3" /> Facebook
                          </span>
                        )}
                      </div>
                    </div>

                    {/* Quotas */}
                    <div>
                      <h4 className="font-semibold text-sm text-gray-700 mb-2">Quotas</h4>
                      <div className="grid grid-cols-2 gap-2 text-sm">
                        <div>
                          <p className="text-gray-600">Leads</p>
                          <p className="font-semibold">{pkg.quotas.lead_generation_limit}</p>
                        </div>
                        <div>
                          <p className="text-gray-600">Emails</p>
                          <p className="font-semibold">{pkg.quotas.email_sending_limit}</p>
                        </div>
                        <div>
                          <p className="text-gray-600">Team</p>
                          <p className="font-semibold">{pkg.quotas.team_members_limit}</p>
                        </div>
                        <div>
                          <p className="text-gray-600">Campaigns</p>
                          <p className="font-semibold">{pkg.quotas.campaigns_limit}</p>
                        </div>
                      </div>
                    </div>

                    {/* Actions */}
                    <div className="flex gap-2 pt-4 border-t">
                      <Button 
                        variant="outline" 
                        size="sm" 
                        className="flex-1"
                        onClick={() => handleEdit(pkg)}
                      >
                        <Edit className="h-4 w-4 mr-1" />
                        Edit
                      </Button>
                      <Button 
                        variant="outline" 
                        size="sm" 
                        className={pkg.is_active ? "text-orange-600 hover:text-orange-700" : "text-green-600 hover:text-green-700"}
                        onClick={() => handleToggleActive(pkg)}
                        title={pkg.is_active ? "Archive package" : "Activate package"}
                      >
                        {pkg.is_active ? <Archive className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
                      </Button>
                      <Button 
                        variant="outline" 
                        size="sm" 
                        className="text-red-600 hover:text-red-700"
                        onClick={() => handleDelete(pkg)}
                        title="Delete package"
                      >
                        <Trash2 className="h-4 w-4" />
                      </Button>
                    </div>
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        )}

        {/* Edit Package Modal */}
        {editingPackage && (
          <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
            <div className="bg-white rounded-lg max-w-2xl w-full max-h-[90vh] overflow-y-auto">
              <div className="p-6">
                <div className="flex justify-between items-center mb-6">
                  <h2 className="text-2xl font-bold">Edit Package: {editingPackage.display_name}</h2>
                  <button onClick={handleCloseEdit} className="text-gray-500 hover:text-gray-700">
                    <X className="h-6 w-6" />
                  </button>
                </div>

                <div className="space-y-4">
                  {/* Basic Info */}
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Display Name</label>
                    <input
                      type="text"
                      value={editingPackage.display_name}
                      onChange={(e) => setEditingPackage({...editingPackage, display_name: e.target.value})}
                      className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Description</label>
                    <textarea
                      value={editingPackage.description}
                      onChange={(e) => setEditingPackage({...editingPackage, description: e.target.value})}
                      className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
                      rows={3}
                    />
                  </div>

                  {/* Pricing */}
                  <div className="grid grid-cols-2 gap-4">
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">Monthly Price ($)</label>
                      <input
                        type="number"
                        value={editingPackage.price_monthly}
                        onChange={(e) => setEditingPackage({...editingPackage, price_monthly: parseFloat(e.target.value)})}
                        className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
                      />
                    </div>
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">Yearly Price ($)</label>
                      <input
                        type="number"
                        value={editingPackage.price_yearly}
                        onChange={(e) => setEditingPackage({...editingPackage, price_yearly: parseFloat(e.target.value)})}
                        className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
                      />
                    </div>
                  </div>

                  {/* Quotas */}
                  <div className="border-t pt-4">
                    <h3 className="font-semibold text-lg mb-3">Quotas</h3>
                    <div className="grid grid-cols-2 gap-4">
                      <div>
                        <label className="block text-sm font-medium text-gray-700 mb-2">Lead Generation Limit</label>
                        <input
                          type="number"
                          value={editingPackage.quotas.lead_generation_limit}
                          onChange={(e) => setEditingPackage({
                            ...editingPackage,
                            quotas: {...editingPackage.quotas, lead_generation_limit: parseInt(e.target.value)}
                          })}
                          className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
                        />
                      </div>
                      <div>
                        <label className="block text-sm font-medium text-gray-700 mb-2">Email Sending Limit</label>
                        <input
                          type="number"
                          value={editingPackage.quotas.email_sending_limit}
                          onChange={(e) => setEditingPackage({
                            ...editingPackage,
                            quotas: {...editingPackage.quotas, email_sending_limit: parseInt(e.target.value)}
                          })}
                          className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
                        />
                      </div>
                      <div>
                        <label className="block text-sm font-medium text-gray-700 mb-2">Team Members Limit</label>
                        <input
                          type="number"
                          value={editingPackage.quotas.team_members_limit}
                          onChange={(e) => setEditingPackage({
                            ...editingPackage,
                            quotas: {...editingPackage.quotas, team_members_limit: parseInt(e.target.value)}
                          })}
                          className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
                        />
                      </div>
                      <div>
                        <label className="block text-sm font-medium text-gray-700 mb-2">Campaigns Limit</label>
                        <input
                          type="number"
                          value={editingPackage.quotas.campaigns_limit}
                          onChange={(e) => setEditingPackage({
                            ...editingPackage,
                            quotas: {...editingPackage.quotas, campaigns_limit: parseInt(e.target.value)}
                          })}
                          className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
                        />
                      </div>
                    </div>
                  </div>

                  {/* Platforms */}
                  <div className="border-t pt-4">
                    <h3 className="font-semibold text-lg mb-3">Scraping Platforms</h3>
                    <div className="space-y-2">
                      <label className="flex items-center gap-2">
                        <input
                          type="checkbox"
                          checked={editingPackage.scraping_platforms.google_maps}
                          onChange={(e) => setEditingPackage({
                            ...editingPackage,
                            scraping_platforms: {...editingPackage.scraping_platforms, google_maps: e.target.checked}
                          })}
                          className="rounded"
                        />
                        <span>Google Maps</span>
                      </label>
                      <label className="flex items-center gap-2">
                        <input
                          type="checkbox"
                          checked={editingPackage.scraping_platforms.linkedin}
                          onChange={(e) => setEditingPackage({
                            ...editingPackage,
                            scraping_platforms: {...editingPackage.scraping_platforms, linkedin: e.target.checked}
                          })}
                          className="rounded"
                        />
                        <span>LinkedIn</span>
                      </label>
                      <label className="flex items-center gap-2">
                        <input
                          type="checkbox"
                          checked={editingPackage.scraping_platforms.facebook}
                          onChange={(e) => setEditingPackage({
                            ...editingPackage,
                            scraping_platforms: {...editingPackage.scraping_platforms, facebook: e.target.checked}
                          })}
                          className="rounded"
                        />
                        <span>Facebook</span>
                      </label>
                    </div>
                  </div>

                  {/* AI Features */}
                  <div className="border-t pt-4">
                    <h3 className="font-semibold text-lg mb-3">AI Features</h3>
                    <div className="space-y-2">
                      <label className="flex items-center gap-2">
                        <input
                          type="checkbox"
                          checked={editingPackage.ai_features.email_generation}
                          onChange={(e) => setEditingPackage({
                            ...editingPackage,
                            ai_features: {...editingPackage.ai_features, email_generation: e.target.checked}
                          })}
                          className="rounded"
                        />
                        <span>AI Email Generation</span>
                      </label>
                      <label className="flex items-center gap-2">
                        <input
                          type="checkbox"
                          checked={editingPackage.ai_features.response_analysis}
                          onChange={(e) => setEditingPackage({
                            ...editingPackage,
                            ai_features: {...editingPackage.ai_features, response_analysis: e.target.checked}
                          })}
                          className="rounded"
                        />
                        <span>AI Response Analysis</span>
                      </label>
                      <label className="flex items-center gap-2">
                        <input
                          type="checkbox"
                          checked={editingPackage.ai_features.lead_scoring}
                          onChange={(e) => setEditingPackage({
                            ...editingPackage,
                            ai_features: {...editingPackage.ai_features, lead_scoring: e.target.checked}
                          })}
                          className="rounded"
                        />
                        <span>AI Lead Scoring</span>
                      </label>
                    </div>
                  </div>

                  {/* Advanced Features */}
                  <div className="border-t pt-4">
                    <h3 className="font-semibold text-lg mb-3">Advanced Features</h3>
                    <div className="space-y-2">
                      <label className="flex items-center gap-2">
                        <input
                          type="checkbox"
                          checked={editingPackage.advanced_features.priority_support}
                          onChange={(e) => setEditingPackage({
                            ...editingPackage,
                            advanced_features: {...editingPackage.advanced_features, priority_support: e.target.checked}
                          })}
                          className="rounded"
                        />
                        <span>Priority Support</span>
                      </label>
                      <label className="flex items-center gap-2">
                        <input
                          type="checkbox"
                          checked={editingPackage.advanced_features.api_access}
                          onChange={(e) => setEditingPackage({
                            ...editingPackage,
                            advanced_features: {...editingPackage.advanced_features, api_access: e.target.checked}
                          })}
                          className="rounded"
                        />
                        <span>API Access</span>
                      </label>
                      <label className="flex items-center gap-2">
                        <input
                          type="checkbox"
                          checked={editingPackage.advanced_features.webhooks}
                          onChange={(e) => setEditingPackage({
                            ...editingPackage,
                            advanced_features: {...editingPackage.advanced_features, webhooks: e.target.checked}
                          })}
                          className="rounded"
                        />
                        <span>Webhooks</span>
                      </label>
                      <label className="flex items-center gap-2">
                        <input
                          type="checkbox"
                          checked={editingPackage.advanced_features.custom_integrations}
                          onChange={(e) => setEditingPackage({
                            ...editingPackage,
                            advanced_features: {...editingPackage.advanced_features, custom_integrations: e.target.checked}
                          })}
                          className="rounded"
                        />
                        <span>Custom Integrations</span>
                      </label>
                      <label className="flex items-center gap-2">
                        <input
                          type="checkbox"
                          checked={editingPackage.advanced_features.dedicated_account_manager}
                          onChange={(e) => setEditingPackage({
                            ...editingPackage,
                            advanced_features: {...editingPackage.advanced_features, dedicated_account_manager: e.target.checked}
                          })}
                          className="rounded"
                        />
                        <span>Dedicated Account Manager</span>
                      </label>
                      <label className="flex items-center gap-2">
                        <input
                          type="checkbox"
                          checked={editingPackage.advanced_features.white_label_options}
                          onChange={(e) => setEditingPackage({
                            ...editingPackage,
                            advanced_features: {...editingPackage.advanced_features, white_label_options: e.target.checked}
                          })}
                          className="rounded"
                        />
                        <span>White-label Options</span>
                      </label>
                    </div>
                  </div>

                  {/* Actions */}
                  <div className="flex gap-3 pt-6 border-t">
                    <Button onClick={handleSaveEdit} className="flex-1">
                      Save Changes
                    </Button>
                    <Button variant="outline" onClick={handleCloseEdit} className="flex-1">
                      Cancel
                    </Button>
                  </div>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* Create Package Modal */}
        {showCreateModal && (
          <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
            <div className="bg-white rounded-lg max-w-2xl w-full max-h-[90vh] overflow-y-auto">
              <div className="p-6">
                <div className="flex justify-between items-center mb-6">
                  <h2 className="text-2xl font-bold">Create New Package</h2>
                  <button onClick={() => setShowCreateModal(false)} className="text-gray-500 hover:text-gray-700">
                    <X className="h-6 w-6" />
                  </button>
                </div>

                <div className="space-y-4">
                  {/* Basic Info */}
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Package Name (Internal)</label>
                    <input
                      type="text"
                      value={newPackage.name}
                      onChange={(e) => setNewPackage({...newPackage, name: e.target.value})}
                      placeholder="e.g., starter, pro, business"
                      className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
                    />
                    <p className="text-xs text-gray-500 mt-1">Lowercase, no spaces (used as identifier)</p>
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Display Name</label>
                    <input
                      type="text"
                      value={newPackage.display_name}
                      onChange={(e) => setNewPackage({...newPackage, display_name: e.target.value})}
                      placeholder="e.g., Starter Plan, Pro Plan"
                      className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Description</label>
                    <textarea
                      value={newPackage.description}
                      onChange={(e) => setNewPackage({...newPackage, description: e.target.value})}
                      placeholder="Brief description of the package"
                      className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
                      rows={3}
                    />
                  </div>

                  {/* Pricing */}
                  <div className="border-t pt-4">
                    <h3 className="font-semibold text-lg mb-3">Pricing</h3>
                    <div className="grid grid-cols-2 gap-4">
                      <div>
                        <label className="block text-sm font-medium text-gray-700 mb-2">Monthly Price ($)</label>
                        <input
                          type="number"
                          value={newPackage.price_monthly}
                          onChange={(e) => setNewPackage({...newPackage, price_monthly: parseFloat(e.target.value) || 0})}
                          className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
                        />
                      </div>
                      <div>
                        <label className="block text-sm font-medium text-gray-700 mb-2">Yearly Price ($)</label>
                        <input
                          type="number"
                          value={newPackage.price_yearly}
                          onChange={(e) => setNewPackage({...newPackage, price_yearly: parseFloat(e.target.value) || 0})}
                          className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
                        />
                      </div>
                    </div>
                  </div>

                  {/* Trial Settings */}
                  <div className="border-t pt-4">
                    <h3 className="font-semibold text-lg mb-3">Trial Settings</h3>
                    <label className="flex items-center gap-2 mb-3">
                      <input
                        type="checkbox"
                        checked={newPackage.is_trial}
                        onChange={(e) => setNewPackage({...newPackage, is_trial: e.target.checked})}
                        className="rounded"
                      />
                      <span>This is a trial package</span>
                    </label>
                    {newPackage.is_trial && (
                      <div>
                        <label className="block text-sm font-medium text-gray-700 mb-2">Trial Duration (days)</label>
                        <input
                          type="number"
                          value={newPackage.trial_duration_days}
                          onChange={(e) => setNewPackage({...newPackage, trial_duration_days: parseInt(e.target.value) || 14})}
                          className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
                        />
                      </div>
                    )}
                  </div>

                  {/* Quotas */}
                  <div className="border-t pt-4">
                    <h3 className="font-semibold text-lg mb-3">Quotas</h3>
                    <div className="grid grid-cols-2 gap-4">
                      <div>
                        <label className="block text-sm font-medium text-gray-700 mb-2">Lead Generation Limit</label>
                        <input
                          type="number"
                          value={newPackage.quotas.lead_generation_limit}
                          onChange={(e) => setNewPackage({
                            ...newPackage,
                            quotas: {...newPackage.quotas, lead_generation_limit: parseInt(e.target.value) || 0}
                          })}
                          className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
                        />
                      </div>
                      <div>
                        <label className="block text-sm font-medium text-gray-700 mb-2">Email Sending Limit</label>
                        <input
                          type="number"
                          value={newPackage.quotas.email_sending_limit}
                          onChange={(e) => setNewPackage({
                            ...newPackage,
                            quotas: {...newPackage.quotas, email_sending_limit: parseInt(e.target.value) || 0}
                          })}
                          className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
                        />
                      </div>
                      <div>
                        <label className="block text-sm font-medium text-gray-700 mb-2">Team Members Limit</label>
                        <input
                          type="number"
                          value={newPackage.quotas.team_members_limit}
                          onChange={(e) => setNewPackage({
                            ...newPackage,
                            quotas: {...newPackage.quotas, team_members_limit: parseInt(e.target.value) || 0}
                          })}
                          className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
                        />
                      </div>
                      <div>
                        <label className="block text-sm font-medium text-gray-700 mb-2">Campaigns Limit</label>
                        <input
                          type="number"
                          value={newPackage.quotas.campaigns_limit}
                          onChange={(e) => setNewPackage({
                            ...newPackage,
                            quotas: {...newPackage.quotas, campaigns_limit: parseInt(e.target.value) || 0}
                          })}
                          className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
                        />
                      </div>
                    </div>
                  </div>

                  {/* Platforms */}
                  <div className="border-t pt-4">
                    <h3 className="font-semibold text-lg mb-3">Scraping Platforms</h3>
                    <div className="space-y-2">
                      <label className="flex items-center gap-2">
                        <input
                          type="checkbox"
                          checked={newPackage.scraping_platforms.google_maps}
                          onChange={(e) => setNewPackage({
                            ...newPackage,
                            scraping_platforms: {...newPackage.scraping_platforms, google_maps: e.target.checked}
                          })}
                          className="rounded"
                        />
                        <span>Google Maps</span>
                      </label>
                      <label className="flex items-center gap-2">
                        <input
                          type="checkbox"
                          checked={newPackage.scraping_platforms.linkedin}
                          onChange={(e) => setNewPackage({
                            ...newPackage,
                            scraping_platforms: {...newPackage.scraping_platforms, linkedin: e.target.checked}
                          })}
                          className="rounded"
                        />
                        <span>LinkedIn</span>
                      </label>
                      <label className="flex items-center gap-2">
                        <input
                          type="checkbox"
                          checked={newPackage.scraping_platforms.facebook}
                          onChange={(e) => setNewPackage({
                            ...newPackage,
                            scraping_platforms: {...newPackage.scraping_platforms, facebook: e.target.checked}
                          })}
                          className="rounded"
                        />
                        <span>Facebook</span>
                      </label>
                    </div>
                  </div>

                  {/* AI Features */}
                  <div className="border-t pt-4">
                    <h3 className="font-semibold text-lg mb-3">AI Features</h3>
                    <div className="space-y-2">
                      <label className="flex items-center gap-2">
                        <input
                          type="checkbox"
                          checked={newPackage.ai_features.email_generation}
                          onChange={(e) => setNewPackage({
                            ...newPackage,
                            ai_features: {...newPackage.ai_features, email_generation: e.target.checked}
                          })}
                          className="rounded"
                        />
                        <span>AI Email Generation</span>
                      </label>
                      <label className="flex items-center gap-2">
                        <input
                          type="checkbox"
                          checked={newPackage.ai_features.response_analysis}
                          onChange={(e) => setNewPackage({
                            ...newPackage,
                            ai_features: {...newPackage.ai_features, response_analysis: e.target.checked}
                          })}
                          className="rounded"
                        />
                        <span>AI Response Analysis</span>
                      </label>
                      <label className="flex items-center gap-2">
                        <input
                          type="checkbox"
                          checked={newPackage.ai_features.lead_scoring}
                          onChange={(e) => setNewPackage({
                            ...newPackage,
                            ai_features: {...newPackage.ai_features, lead_scoring: e.target.checked}
                          })}
                          className="rounded"
                        />
                        <span>AI Lead Scoring</span>
                      </label>
                    </div>
                  </div>

                  {/* Advanced Features */}
                  <div className="border-t pt-4">
                    <h3 className="font-semibold text-lg mb-3">Advanced Features</h3>
                    <div className="space-y-2">
                      <label className="flex items-center gap-2">
                        <input
                          type="checkbox"
                          checked={newPackage.advanced_features.priority_support}
                          onChange={(e) => setNewPackage({
                            ...newPackage,
                            advanced_features: {...newPackage.advanced_features, priority_support: e.target.checked}
                          })}
                          className="rounded"
                        />
                        <span>Priority Support</span>
                      </label>
                      <label className="flex items-center gap-2">
                        <input
                          type="checkbox"
                          checked={newPackage.advanced_features.api_access}
                          onChange={(e) => setNewPackage({
                            ...newPackage,
                            advanced_features: {...newPackage.advanced_features, api_access: e.target.checked}
                          })}
                          className="rounded"
                        />
                        <span>API Access</span>
                      </label>
                      <label className="flex items-center gap-2">
                        <input
                          type="checkbox"
                          checked={newPackage.advanced_features.webhooks}
                          onChange={(e) => setNewPackage({
                            ...newPackage,
                            advanced_features: {...newPackage.advanced_features, webhooks: e.target.checked}
                          })}
                          className="rounded"
                        />
                        <span>Webhooks</span>
                      </label>
                      <label className="flex items-center gap-2">
                        <input
                          type="checkbox"
                          checked={newPackage.advanced_features.custom_integrations}
                          onChange={(e) => setNewPackage({
                            ...newPackage,
                            advanced_features: {...newPackage.advanced_features, custom_integrations: e.target.checked}
                          })}
                          className="rounded"
                        />
                        <span>Custom Integrations</span>
                      </label>
                      <label className="flex items-center gap-2">
                        <input
                          type="checkbox"
                          checked={newPackage.advanced_features.dedicated_account_manager}
                          onChange={(e) => setNewPackage({
                            ...newPackage,
                            advanced_features: {...newPackage.advanced_features, dedicated_account_manager: e.target.checked}
                          })}
                          className="rounded"
                        />
                        <span>Dedicated Account Manager</span>
                      </label>
                      <label className="flex items-center gap-2">
                        <input
                          type="checkbox"
                          checked={newPackage.advanced_features.white_label_options}
                          onChange={(e) => setNewPackage({
                            ...newPackage,
                            advanced_features: {...newPackage.advanced_features, white_label_options: e.target.checked}
                          })}
                          className="rounded"
                        />
                        <span>White-label Options</span>
                      </label>
                    </div>
                  </div>

                  {/* Actions */}
                  <div className="flex gap-3 pt-6 border-t">
                    <Button onClick={handleCreatePackage} className="flex-1">
                      Create Package
                    </Button>
                    <Button variant="outline" onClick={() => setShowCreateModal(false)} className="flex-1">
                      Cancel
                    </Button>
                  </div>
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
    </DashboardLayout>
  );
};
