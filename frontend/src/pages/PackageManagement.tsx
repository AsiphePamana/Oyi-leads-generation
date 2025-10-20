import React, { useEffect, useState } from 'react';
import { DashboardLayout } from '../components/layout/DashboardLayout';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '../components/ui/Card';
import { Button } from '../components/ui/Button';
import { Package, Plus, Edit, Trash2, Check, X } from 'lucide-react';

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
  is_active: boolean;
}

export const PackageManagement: React.FC = () => {
  const [packages, setPackages] = useState<PackageData[]>([]);
  const [loading, setLoading] = useState(true);
  const [editingPackage, setEditingPackage] = useState<PackageData | null>(null);
  const [showCreateModal, setShowCreateModal] = useState(false);

  useEffect(() => {
    fetchPackages();
  }, []);

  const fetchPackages = async () => {
    try {
      const token = localStorage.getItem('access_token') || localStorage.getItem('token');
      const apiBaseUrl = import.meta.env.VITE_API_URL || 'http://localhost:8000';
      const response = await fetch(`${apiBaseUrl}/api/v1/super-admin/packages`, {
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
      const response = await fetch(`${apiBaseUrl}/api/v1/super-admin/packages/${editingPackage.id}`, {
        method: 'PUT',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(editingPackage)
      });

      if (response.ok) {
        alert('Package updated successfully!');
        fetchPackages();
        setEditingPackage(null);
      } else {
        alert('Failed to update package');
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
        alert('Failed to delete package');
      }
    } catch (error) {
      console.error('Error deleting package:', error);
      alert('Error deleting package');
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
          <Button 
            className="flex items-center gap-2"
            onClick={() => setShowCreateModal(true)}
          >
            <Plus className="h-4 w-4" />
            Create Package
          </Button>
        </div>

        {loading ? (
          <div className="text-center py-12">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary mx-auto"></div>
            <p className="mt-4 text-gray-600">Loading packages...</p>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {packages.map((pkg) => (
              <Card key={pkg.id} className="relative">
                <CardHeader>
                  <div className="flex justify-between items-start">
                    <div>
                      <CardTitle className="flex items-center gap-2">
                        <Package className="h-5 w-5" />
                        {pkg.display_name}
                      </CardTitle>
                      <CardDescription>{pkg.description}</CardDescription>
                    </div>
                    {pkg.is_trial && (
                      <span className="bg-blue-100 text-blue-800 text-xs px-2 py-1 rounded">
                        Trial
                      </span>
                    )}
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
                        className="text-red-600 hover:text-red-700"
                        onClick={() => handleDelete(pkg)}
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
            <div className="bg-white rounded-lg max-w-md w-full p-6">
              <div className="flex justify-between items-center mb-4">
                <h2 className="text-2xl font-bold">Create Package</h2>
                <button onClick={() => setShowCreateModal(false)} className="text-gray-500 hover:text-gray-700">
                  <X className="h-6 w-6" />
                </button>
              </div>
              <p className="text-gray-600 mb-4">
                Package creation form will be implemented here. You'll be able to set:
              </p>
              <ul className="list-disc list-inside text-gray-600 space-y-2 mb-6">
                <li>Package name and description</li>
                <li>Monthly and yearly pricing</li>
                <li>Lead generation limits</li>
                <li>Email sending limits</li>
                <li>Team member limits</li>
                <li>Available platforms</li>
              </ul>
              <Button onClick={() => setShowCreateModal(false)} className="w-full">
                Close
              </Button>
            </div>
          </div>
        )}
      </div>
    </DashboardLayout>
  );
};
