import React, { useState, useEffect } from 'react';
import { DashboardLayout } from '../components/layout/DashboardLayout';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/Card';
import { Button } from '../components/ui/Button';
import { Input } from '../components/ui/Input';
import { Target, Plus, Edit, Trash2, MapPin, Briefcase, Tag, Save, X } from 'lucide-react';

interface TargetMarket {
  id: number;
  name: string;
  industry: string;
  location: {
    street?: string;
    city: string;
    province: string;
    country: string;
  };
  keywords: string[];
  filters: {
    company_size?: string;
    revenue_range?: string;
    job_titles?: string[];
  };
  created_at: string;
}

export const TargetMarket: React.FC = () => {
  const [targets, setTargets] = useState<TargetMarket[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [showForm, setShowForm] = useState(false);
  const [editingTarget, setEditingTarget] = useState<TargetMarket | null>(null);

  // Form state
  const [formData, setFormData] = useState({
    name: '',
    industry: '',
    street: '',
    city: '',
    province: '',
    country: '',
    keywords: '',
    company_size: '',
    revenue_range: '',
    job_titles: ''
  });

  useEffect(() => {
    fetchTargets();
  }, []);

  const fetchTargets = async () => {
    setLoading(true);
    setError(null);

    try {
      const token = localStorage.getItem('access_token') || localStorage.getItem('token');
      const response = await fetch('http://localhost:8000/api/v1/target-markets', {
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        }
      });

      if (!response.ok) {
        throw new Error('Failed to fetch target markets');
      }

      const data = await response.json();
      setTargets(data);
    } catch (err: any) {
      console.error('Error fetching targets:', err);
      setError(err.message || 'Failed to load target markets');
      // Set mock data for development
      setTargets([
        {
          id: 1,
          name: 'Tech Startups in SF',
          industry: 'Technology',
          location: {
            city: 'San Francisco',
            province: 'California',
            country: 'USA'
          },
          keywords: ['SaaS', 'AI', 'Cloud Computing'],
          filters: {
            company_size: '10-50',
            job_titles: ['CEO', 'CTO', 'VP Engineering']
          },
          created_at: new Date().toISOString()
        }
      ]);
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);

    try {
      const token = localStorage.getItem('access_token') || localStorage.getItem('token');
      
      const payload = {
        name: formData.name,
        industry: formData.industry,
        location: {
          street: formData.street || undefined,
          city: formData.city,
          province: formData.province,
          country: formData.country
        },
        keywords: formData.keywords.split(',').map(k => k.trim()).filter(k => k),
        filters: {
          company_size: formData.company_size || undefined,
          revenue_range: formData.revenue_range || undefined,
          job_titles: formData.job_titles.split(',').map(j => j.trim()).filter(j => j)
        }
      };

      const url = editingTarget
        ? `http://localhost:8000/api/v1/target-markets/${editingTarget.id}`
        : 'http://localhost:8000/api/v1/target-markets';

      const response = await fetch(url, {
        method: editingTarget ? 'PUT' : 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(payload)
      });

      if (!response.ok) {
        throw new Error('Failed to save target market');
      }

      await fetchTargets();
      handleCancel();
      alert(`Target market ${editingTarget ? 'updated' : 'created'} successfully!`);
    } catch (err: any) {
      console.error('Error saving target:', err);
      alert(err.message || 'Failed to save target market');
    } finally {
      setLoading(false);
    }
  };

  const handleEdit = (target: TargetMarket) => {
    setEditingTarget(target);
    setFormData({
      name: target.name,
      industry: target.industry,
      street: target.location.street || '',
      city: target.location.city,
      province: target.location.province,
      country: target.location.country,
      keywords: target.keywords.join(', '),
      company_size: target.filters.company_size || '',
      revenue_range: target.filters.revenue_range || '',
      job_titles: target.filters.job_titles?.join(', ') || ''
    });
    setShowForm(true);
  };

  const handleDelete = async (id: number) => {
    if (!window.confirm('Are you sure you want to delete this target market?')) {
      return;
    }

    try {
      const token = localStorage.getItem('access_token') || localStorage.getItem('token');
      const response = await fetch(`http://localhost:8000/api/v1/target-markets/${id}`, {
        method: 'DELETE',
        headers: {
          'Authorization': `Bearer ${token}`
        }
      });

      if (!response.ok) {
        throw new Error('Failed to delete target market');
      }

      setTargets(targets.filter(t => t.id !== id));
      alert('Target market deleted successfully!');
    } catch (err: any) {
      console.error('Error deleting target:', err);
      alert(err.message || 'Failed to delete target market');
    }
  };

  const handleCancel = () => {
    setShowForm(false);
    setEditingTarget(null);
    setFormData({
      name: '',
      industry: '',
      street: '',
      city: '',
      province: '',
      country: '',
      keywords: '',
      company_size: '',
      revenue_range: '',
      job_titles: ''
    });
  };

  return (
    <DashboardLayout>
      <div className="space-y-6">
        {/* Header */}
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">Target Markets</h1>
            <p className="text-gray-600 mt-1">
              Define and save your ideal customer profiles
            </p>
          </div>
          {!showForm && (
            <Button onClick={() => setShowForm(true)} className="flex items-center gap-2">
              <Plus className="h-4 w-4" />
              Add Target Market
            </Button>
          )}
        </div>

        {/* Form */}
        {showForm && (
          <Card>
            <CardHeader>
              <div className="flex items-center justify-between">
                <CardTitle>
                  {editingTarget ? 'Edit Target Market' : 'New Target Market'}
                </CardTitle>
                <Button variant="outline" size="sm" onClick={handleCancel}>
                  <X className="h-4 w-4" />
                </Button>
              </div>
            </CardHeader>
            <CardContent>
              <form onSubmit={handleSubmit} className="space-y-6">
                {/* Basic Info */}
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Target Name *
                    </label>
                    <Input
                      value={formData.name}
                      onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                      placeholder="e.g., Tech Startups in SF"
                      required
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Industry *
                    </label>
                    <Input
                      value={formData.industry}
                      onChange={(e) => setFormData({ ...formData, industry: e.target.value })}
                      placeholder="e.g., Technology, Healthcare"
                      required
                    />
                  </div>
                </div>

                {/* Location */}
                <div>
                  <h3 className="text-lg font-semibold text-gray-900 mb-3 flex items-center gap-2">
                    <MapPin className="h-5 w-5" />
                    Location
                  </h3>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        Street (Optional)
                      </label>
                      <Input
                        value={formData.street}
                        onChange={(e) => setFormData({ ...formData, street: e.target.value })}
                        placeholder="123 Main St"
                      />
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        City *
                      </label>
                      <Input
                        value={formData.city}
                        onChange={(e) => setFormData({ ...formData, city: e.target.value })}
                        placeholder="San Francisco"
                        required
                      />
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        Province/State *
                      </label>
                      <Input
                        value={formData.province}
                        onChange={(e) => setFormData({ ...formData, province: e.target.value })}
                        placeholder="California"
                        required
                      />
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        Country *
                      </label>
                      <Input
                        value={formData.country}
                        onChange={(e) => setFormData({ ...formData, country: e.target.value })}
                        placeholder="USA"
                        required
                      />
                    </div>
                  </div>
                </div>

                {/* Keywords */}
                <div>
                  <h3 className="text-lg font-semibold text-gray-900 mb-3 flex items-center gap-2">
                    <Tag className="h-5 w-5" />
                    Keywords
                  </h3>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Keywords (comma-separated)
                    </label>
                    <Input
                      value={formData.keywords}
                      onChange={(e) => setFormData({ ...formData, keywords: e.target.value })}
                      placeholder="SaaS, AI, Cloud Computing"
                    />
                    <p className="text-xs text-gray-500 mt-1">
                      Enter keywords separated by commas
                    </p>
                  </div>
                </div>

                {/* Filters */}
                <div>
                  <h3 className="text-lg font-semibold text-gray-900 mb-3 flex items-center gap-2">
                    <Briefcase className="h-5 w-5" />
                    Additional Filters
                  </h3>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        Company Size
                      </label>
                      <select
                        value={formData.company_size}
                        onChange={(e) => setFormData({ ...formData, company_size: e.target.value })}
                        className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                      >
                        <option value="">Any Size</option>
                        <option value="1-10">1-10 employees</option>
                        <option value="11-50">11-50 employees</option>
                        <option value="51-200">51-200 employees</option>
                        <option value="201-500">201-500 employees</option>
                        <option value="501+">501+ employees</option>
                      </select>
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        Revenue Range
                      </label>
                      <select
                        value={formData.revenue_range}
                        onChange={(e) => setFormData({ ...formData, revenue_range: e.target.value })}
                        className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                      >
                        <option value="">Any Revenue</option>
                        <option value="0-1M">$0 - $1M</option>
                        <option value="1M-10M">$1M - $10M</option>
                        <option value="10M-50M">$10M - $50M</option>
                        <option value="50M+">$50M+</option>
                      </select>
                    </div>

                    <div className="md:col-span-2">
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        Job Titles (comma-separated)
                      </label>
                      <Input
                        value={formData.job_titles}
                        onChange={(e) => setFormData({ ...formData, job_titles: e.target.value })}
                        placeholder="CEO, CTO, VP Engineering"
                      />
                    </div>
                  </div>
                </div>

                {/* Actions */}
                <div className="flex gap-3 justify-end">
                  <Button type="button" variant="outline" onClick={handleCancel}>
                    Cancel
                  </Button>
                  <Button type="submit" disabled={loading} className="flex items-center gap-2">
                    <Save className="h-4 w-4" />
                    {loading ? 'Saving...' : editingTarget ? 'Update Target' : 'Save Target'}
                  </Button>
                </div>
              </form>
            </CardContent>
          </Card>
        )}

        {/* Targets List */}
        {loading && !showForm ? (
          <div className="text-center py-12">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto"></div>
            <p className="text-gray-600 mt-4">Loading target markets...</p>
          </div>
        ) : targets.length === 0 && !showForm ? (
          <Card>
            <CardContent className="py-12 text-center">
              <Target className="h-12 w-12 text-gray-400 mx-auto mb-4" />
              <h3 className="text-lg font-semibold text-gray-900 mb-2">No target markets yet</h3>
              <p className="text-gray-600 mb-4">
                Create your first target market to start generating qualified leads
              </p>
              <Button onClick={() => setShowForm(true)}>
                <Plus className="h-4 w-4 mr-2" />
                Add Target Market
              </Button>
            </CardContent>
          </Card>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {targets.map((target) => (
              <Card key={target.id} className="hover:shadow-lg transition-shadow">
                <CardHeader>
                  <div className="flex items-start justify-between">
                    <div className="flex-1">
                      <CardTitle className="text-lg">{target.name}</CardTitle>
                      <p className="text-sm text-gray-600 mt-1">{target.industry}</p>
                    </div>
                    <div className="flex gap-2">
                      <Button
                        variant="outline"
                        size="sm"
                        onClick={() => handleEdit(target)}
                      >
                        <Edit className="h-3 w-3" />
                      </Button>
                      <Button
                        variant="outline"
                        size="sm"
                        onClick={() => handleDelete(target.id)}
                        className="text-red-600 hover:text-red-700"
                      >
                        <Trash2 className="h-3 w-3" />
                      </Button>
                    </div>
                  </div>
                </CardHeader>
                <CardContent>
                  <div className="space-y-3">
                    {/* Location */}
                    <div>
                      <p className="text-xs text-gray-500 mb-1 flex items-center gap-1">
                        <MapPin className="h-3 w-3" />
                        Location
                      </p>
                      <p className="text-sm text-gray-900">
                        {target.location.city}, {target.location.province}, {target.location.country}
                      </p>
                    </div>

                    {/* Keywords */}
                    {target.keywords.length > 0 && (
                      <div>
                        <p className="text-xs text-gray-500 mb-1 flex items-center gap-1">
                          <Tag className="h-3 w-3" />
                          Keywords
                        </p>
                        <div className="flex flex-wrap gap-1">
                          {target.keywords.map((keyword, index) => (
                            <span
                              key={index}
                              className="inline-block px-2 py-0.5 text-xs rounded bg-blue-100 text-blue-800"
                            >
                              {keyword}
                            </span>
                          ))}
                        </div>
                      </div>
                    )}

                    {/* Filters */}
                    {target.filters.company_size && (
                      <div>
                        <p className="text-xs text-gray-500">Company Size</p>
                        <p className="text-sm text-gray-900">{target.filters.company_size} employees</p>
                      </div>
                    )}
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        )}

        {/* Error State */}
        {error && !loading && (
          <Card className="border-red-200 bg-red-50">
            <CardContent className="pt-6">
              <div className="flex items-center gap-3">
                <div className="flex-1">
                  <p className="text-sm font-medium text-red-900">Error loading target markets</p>
                  <p className="text-sm text-red-700">{error}</p>
                </div>
                <Button variant="outline" size="sm" onClick={fetchTargets}>
                  Retry
                </Button>
              </div>
            </CardContent>
          </Card>
        )}
      </div>
    </DashboardLayout>
  );
};
