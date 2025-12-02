import React, { useState, useEffect, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import { DashboardLayout } from '../components/layout/DashboardLayout';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/Card';
import { Button } from '../components/ui/Button';
import { Toast } from '../components/ui/Toast';
import {
  Search, MapPin, Briefcase, Users, Building2, 
  Loader2, CheckCircle, XCircle, Download, Save, Lock, Sparkles
} from 'lucide-react';
import { API_URL, API_BASE_URL } from '../lib/api';

interface Platform {
  id: string;
  name: string;
  description: string;
  available: boolean;
  filters: string[];
  requires_upgrade: boolean;
  beta?: boolean;  // Indicates if platform is in beta testing
}

interface CurrentPackage {
  id: number;
  name: string;
  scraping_enabled: boolean;
}

interface QuotaInfo {
  quota_limit: number;
  quota_used: number;
  quota_remaining: number;
  percentage_used: number;
}

interface GeneratedLead {
  first_name?: string;
  last_name?: string;
  company: string;
  email: string;
  email_verified: boolean;
  phone: string;
  website: string;
  address: string;
  city: string;
  source: string;
  job_title?: string;  // Business category (e.g., "Hotel", "Restaurant")
}

export function LeadGeneration() {
  const navigate = useNavigate();
  const [platforms, setPlatforms] = useState<Platform[]>([]);
  const [currentPackage, setCurrentPackage] = useState<CurrentPackage | null>(null);
  const [selectedPlatform, setSelectedPlatform] = useState<string>('google_maps');
  const [quota, setQuota] = useState<QuotaInfo | null>(null);
  const [showUpgradePrompt, setShowUpgradePrompt] = useState(false);
  const [showToast, setShowToast] = useState(false);
  const [toastMessage, setToastMessage] = useState('');
  const [toastType, setToastType] = useState<'success' | 'error' | 'info' | 'warning'>('info');
  const [organizationName, setOrganizationName] = useState<string>('');
  
  // Form state
  const [industry, setIndustry] = useState('');
  const [location, setLocation] = useState('');
  const [businessType, setBusinessType] = useState('');
  const [jobTitles, setJobTitles] = useState<string[]>(['']);
  const [companySize, setCompanySize] = useState('');
  const [maxResults, setMaxResults] = useState(50);
  
  // Generation state
  const [isGenerating, setIsGenerating] = useState(false);
  const [progress, setProgress] = useState(0);
  const [progressMessage, setProgressMessage] = useState('');
  const [generatedLeads, setGeneratedLeads] = useState<GeneratedLead[]>([]);
  const [selectedLeads, setSelectedLeads] = useState<Set<number>>(new Set());
  const [wsConnection, setWsConnection] = useState<WebSocket | null>(null);
  const pollingIntervalRef = useRef<NodeJS.Timeout | null>(null);
  
  useEffect(() => {
    fetchOrganization();
    fetchPlatforms();
    fetchQuota();
  }, []);

  // Cleanup WebSocket on component unmount
  useEffect(() => {
    return () => {
      if (wsConnection && wsConnection.readyState === WebSocket.OPEN) {
        wsConnection.close();
      }
    };
  }, [wsConnection]);

  const fetchOrganization = async () => {
    try {
      const token = localStorage.getItem('access_token') || localStorage.getItem('token');
      // Using API_URL from lib/api
      const response = await fetch(`${API_URL}/organizations/`, {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      
      if (response.ok) {
        const orgs = await response.json();
        if (orgs && orgs.length > 0) {
          setOrganizationName(orgs[0].name);
        }
      }
    } catch (error) {
      console.error('Error fetching organization:', error);
    }
  };

  // Check if user has access to lead generation
  const hasAccess = currentPackage?.scraping_enabled === true;

  const fetchPlatforms = async () => {
    try {
      const token = localStorage.getItem('access_token') || localStorage.getItem('token');
      // Using API_URL from lib/api
      const response = await fetch(`${API_URL}/lead-generation/platforms`, {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      
      if (response.ok) {
        const data = await response.json();
        setPlatforms(data.platforms || []);
        setCurrentPackage(data.current_package);
        
        // Auto-select first available platform
        const firstAvailable = data.platforms.find((p: Platform) => p.available);
        if (firstAvailable) {
          setSelectedPlatform(firstAvailable.id);
        }
      }
    } catch (error) {
      console.error('Error fetching platforms:', error);
    }
  };

  const fetchQuota = async () => {
    try {
      const token = localStorage.getItem('access_token') || localStorage.getItem('token');
      // Using API_URL from lib/api
      
      // Try new scraping API first
      let response = await fetch(`${API_URL}/scraping/quota`, {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      
      if (response.ok) {
        const data = await response.json();
        setQuota({
          quota_limit: data.quota_limit,
          quota_used: data.quota_used,
          quota_remaining: data.quota_remaining,
          percentage_used: data.quota_used > 0 ? Math.round((data.quota_used / data.quota_limit) * 100) : 0
        });
        return;
      }
      
      // Fallback to old endpoint
      response = await fetch(`${API_URL}/lead-generation/quota`, {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      
      if (response.ok) {
        const data = await response.json();
        setQuota(data);
      }
    } catch (error) {
      console.error('Error fetching quota:', error);
    }
  };

  const connectWebSocket = (taskId: string) => {
    // Determine WebSocket URL based on environment using API_BASE_URL
    const wsProtocol = API_BASE_URL.startsWith('https') ? 'wss' : 'ws';
    const wsHost = API_BASE_URL.replace(/^https?:\/\//, '');
    const wsUrl = `${wsProtocol}://${wsHost}/api/v1/scraping/ws/${taskId}`;
    
    console.log('🔌 Connecting to WebSocket:', wsUrl);
    
    const ws = new WebSocket(wsUrl);
    let timeoutId: NodeJS.Timeout;
    
    ws.onopen = () => {
      console.log('✅ WebSocket connected');
      setWsConnection(ws);
      setProgressMessage('📡 Connected - receiving real-time updates...');
      
      // Detect if no progress after 15 seconds, fall back to HTTP polling
      setTimeout(() => {
        if (progress === 0 && isGenerating) {
          console.warn('⚠️  No progress detected after 15s, falling back to HTTP polling');
          setProgressMessage('⚠️  Slow response detected, switching to backup connection...');
          ws.close();
          pollTaskStatusHTTP(taskId);
        }
      }, 15000);  // 15 seconds
    };
    
    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        console.log('📨 WebSocket message:', data);
        console.log('🔍 Message type:', data.type, 'Percentage:', data.percentage, 'Current:', data.current, 'Total:', data.total);
        
        // Handle different message types
        if (data.type === 'connected') {
          console.log('✅ WebSocket: Connected message received');
          setProgressMessage('Connected - scraping started...');
        }
        else if (data.type === 'ping') {
          // Keepalive ping from server - just log it, no action needed
          console.log('🏓 WebSocket ping received - connection alive');
        }
        else if (data.type === 'progress') {
          const percentage = data.percentage || 0;
          const etaSeconds = data.eta_seconds || 0;
          const current = data.current || 0;
          const total = data.total || maxResults;
          
          console.log(`📊 Updating progress: ${percentage}% (${current}/${total})`);
          setProgress(percentage);
          
          // Format message with ETA
          let message = data.status || 'Processing...';
          if (etaSeconds > 0) {
            const minutes = Math.floor(etaSeconds / 60);
            const seconds = etaSeconds % 60;
            const etaText = minutes > 0 
              ? `${minutes}m ${seconds}s remaining`
              : `${seconds}s remaining`;
            message = `${message} (ETA: ${etaText})`;
          }
          console.log(`💬 Setting message: "${message}"`);
          setProgressMessage(message);
          
          // Refresh quota every 20% progress
          if (percentage % 20 === 0 && percentage > 0) {
            fetchQuota();
          }
        }
        else if (data.type === 'completed' || data.status === 'completed') {
          setProgress(100);
          
          // Use actual leads_created from result, with fallback to current
          const leadsCreated = data.result?.leads_created || data.current || 0;
          const enriched = data.result?.enriched || data.result?.leads_with_emails || leadsCreated;
          
          setProgressMessage(
            `✅ Lead generation completed! Successfully generated ${leadsCreated} new leads ` +
            `(${enriched} with emails). Redirecting to Campaigns page...`
          );
          
          // Show success toast with accurate count
          setToastMessage(`✅ Success! Generated ${leadsCreated} new leads with ${enriched} verified emails!`);
          setToastType('success');
          setShowToast(true);
          
          // Refresh quota immediately
          fetchQuota();
          
          // Redirect to campaigns page after 3 seconds
          setTimeout(() => {
            navigate('/campaigns');
          }, 3000);
          
          setIsGenerating(false);
          ws.close();
        }
        else if (data.type === 'error') {
          console.error('❌ WebSocket error message:', data.message);
          setProgressMessage(`Error: ${data.message}`);
          setToastMessage(`❌ ${data.message}`);
          setToastType('error');
          setShowToast(true);
          setIsGenerating(false);
          ws.close();
        }
      } catch (error) {
        console.error('Error parsing WebSocket message:', error);
      }
    };
    
    ws.onerror = (error) => {
      console.error('❌ WebSocket error:', error);
      console.log('⚠️  Falling back to HTTP polling...');
      ws.close();
      setWsConnection(null);
      // Fallback to HTTP polling
      pollTaskStatusHTTP(taskId);
    };
    
    ws.onclose = (event) => {
      console.log('WebSocket disconnected', event.code, event.reason);
      setWsConnection(null);
      clearTimeout(timeoutId);
      
      // If task is still generating, fall back to HTTP polling
      if (isGenerating) {
        console.log('⚠️  WebSocket closed while task running - falling back to HTTP polling');
        setProgressMessage('📡 Reconnecting... switching to backup connection');
        pollTaskStatusHTTP(taskId);
      }
    };
    
    // Timeout after 10 minutes
    timeoutId = setTimeout(() => {
      if (ws.readyState === WebSocket.OPEN) {
        console.log('⏰ WebSocket timeout - closing connection');
        ws.close();
        if (isGenerating) {
          setProgressMessage('Task timeout - please check leads page');
          setIsGenerating(false);
        }
      }
    }, 600000); // 10 minutes
  };

  // Renamed original function to pollTaskStatusHTTP for fallback
  const pollTaskStatusHTTP = async (taskId: string) => {
    const token = localStorage.getItem('access_token') || localStorage.getItem('token');
    
    // Clear any existing polling interval to prevent duplicates
    if (pollingIntervalRef.current) {
      console.log('⚠️  Clearing existing polling interval');
      clearInterval(pollingIntervalRef.current);
      pollingIntervalRef.current = null;
    }
    
    const pollInterval = setInterval(async () => {
      try {
        // Using API_URL from lib/api
        const response = await fetch(`${API_URL}/scraping/status/${taskId}`, {
          headers: { 'Authorization': `Bearer ${token}` }
        });
        
        if (response.ok) {
          const data = await response.json();
          
          if (data.status === 'in_progress') {
            const current = data.current || 0;
            const total = data.total || maxResults;
            const percentage = data.percentage || (total > 0 ? Math.round((current / total) * 100) : 0);
            const etaSeconds = data.eta_seconds || 0;
            
            setProgress(percentage);
            
            // Format message with ETA if available
            let message = data.message || 'Processing...';
            if (etaSeconds > 0) {
              const minutes = Math.floor(etaSeconds / 60);
              const seconds = etaSeconds % 60;
              const etaText = minutes > 0 
                ? `${minutes}m ${seconds}s remaining`
                : `${seconds}s remaining`;
              message = `${message} (ETA: ${etaText})`;
            }
            setProgressMessage(message);
            
            // Refresh quota every 10% progress
            if (percentage % 10 === 0 && percentage > 0) {
              fetchQuota();
            }
          } else if (data.status === 'completed') {
            clearInterval(pollInterval);
            pollingIntervalRef.current = null;
            setProgress(100);
            
            // Fetch the generated leads
            if (data.result && data.result.success) {
              const leadsCreated = data.result.leads_created || 0;
              const enriched = data.result.enriched || 0;
              
              setProgressMessage(
                ` Successfully generated ${leadsCreated} new leads! ` +
                `(${enriched} with emails). Redirecting to Campaigns page...`
              );
              
              // Show success toast
              setToastMessage(` Success! Generated ${leadsCreated} new leads with ${enriched} verified emails!`);
              setToastType('success');
              setShowToast(true);
              
              // Refresh quota immediately
              await fetchQuota();
              
              // Redirect to campaigns page after 3 seconds to create email campaign
              setTimeout(() => {
                navigate('/campaigns');
              }, 3000);
            } else {
              setProgressMessage('Lead generation completed!');
            }
            
            setIsGenerating(false);
          } else if (data.status === 'failed') {
            clearInterval(pollInterval);
            pollingIntervalRef.current = null;
            setProgressMessage(`Error: ${data.message || 'Lead generation failed'}`);
            setIsGenerating(false);
            
            // Show error toast
            setToastMessage(` Lead generation failed: ${data.message || 'Unknown error'}`);
            setToastType('error');
            setShowToast(true);
          }
        }
      } catch (error) {
        console.error('Error polling task status:', error);
      }
    }, 2000); // Poll every 2 seconds
    
    // Store interval reference
    pollingIntervalRef.current = pollInterval;
    
    // Stop polling after 10 minutes
    setTimeout(() => {
      clearInterval(pollInterval);
      pollingIntervalRef.current = null;
      if (isGenerating) {
        setProgressMessage('Task timeout - please check leads page');
        setIsGenerating(false);
      }
    }, 600000);
  };

  const fetchRecentLeads = async () => {
    try {
      const token = localStorage.getItem('access_token') || localStorage.getItem('token');
      // Using API_URL from lib/api
      const response = await fetch(`${API_URL}/leads?limit=50&sort_by=created_at&sort_order=desc`, {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      
      if (response.ok) {
        const data = await response.json();
        // Convert leads to the expected format
        const formattedLeads = data.leads.map((lead: any) => ({
          company: lead.company,
          email: lead.email,
          email_verified: lead.email_verified || false,
          phone: lead.phone,
          website: lead.website,
          address: lead.address,
          city: lead.city,
          source: lead.source
        }));
        setGeneratedLeads(formattedLeads);
      }
    } catch (error) {
      console.error('Error fetching recent leads:', error);
    }
  };

  const handleGenerateLeads = async () => {
    setIsGenerating(true);
    setProgress(0);
    
    // IMMEDIATE FEEDBACK: Show connection message
    setProgressMessage('🔌 Connecting to scraping service...');
    setGeneratedLeads([]);
    
    // Calculate and show time estimate upfront
    const estimatedMinutes = Math.ceil(maxResults * 0.25);  // Rough estimate: 15 seconds per lead
    const estimatedTimeText = estimatedMinutes < 1 
      ? 'less than 1 minute' 
      : estimatedMinutes === 1 
      ? '1-2 minutes' 
      : `${estimatedMinutes}-${estimatedMinutes + 1} minutes`;
    
    // Show estimate after brief delay
    await new Promise(resolve => setTimeout(resolve, 500));
    setProgressMessage(`⏱️  Estimated time: ${estimatedTimeText} for ${maxResults} ${businessType} leads in ${location}`);

    try {
      const token = localStorage.getItem('access_token') || localStorage.getItem('token');
      // Using API_URL from lib/api
      
      // Use new scraping API
      if (selectedPlatform === 'google_maps') {
        const response = await fetch(`${API_URL}/scraping/google-places`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${token}`
          },
          body: JSON.stringify({
            business_type: businessType,
            location: location,
            max_results: maxResults,
            use_apify: false // Use FREE Playwright scraper! (no API costs)
          })
        });

        if (response.ok) {
          const data = await response.json();
          setProgressMessage(`✅ Connected! Starting search for ${businessType} in ${location}...`);
          
          // Connect WebSocket for real-time progress (with HTTP fallback)
          connectWebSocket(data.task_id);
        } else {
          const error = await response.json();
          setProgressMessage(`Error: ${error.detail || 'Failed to start lead generation'}`);
          setIsGenerating(false);
        }
      } else if (selectedPlatform === 'linkedin') {
        // LinkedIn scraping
        const response = await fetch(`${API_URL}/scraping/linkedin-profiles`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${token}`
          },
          body: JSON.stringify({
            job_title: jobTitles.filter(t => t.trim() !== '')[0] || businessType,
            location: location,
            industry: industry,
            company_size: companySize,
            max_results: maxResults
          })
        });

        if (response.ok) {
          const data = await response.json();
          setProgressMessage('Task started! Scraping LinkedIn profiles...');
          
          // Connect WebSocket for real-time progress (with HTTP fallback)
          connectWebSocket(data.task_id);
        } else {
          const error = await response.json();
          setProgressMessage(`Error: ${error.detail || 'Failed to start LinkedIn scraping'}`);
          setIsGenerating(false);
        }
      } else if (selectedPlatform === 'facebook') {
        // Facebook scraping
        const response = await fetch(`${API_URL}/scraping/facebook-pages`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${token}`
          },
          body: JSON.stringify({
            query: businessType,
            location: location,
            max_results: maxResults
          })
        });

        if (response.ok) {
          const data = await response.json();
          setProgressMessage('Task started! Scraping Facebook pages...');
          
          // Connect WebSocket for real-time progress (with HTTP fallback)
          connectWebSocket(data.task_id);
        } else {
          const error = await response.json();
          setProgressMessage(`Error: ${error.detail || 'Failed to start Facebook scraping'}`);
          setIsGenerating(false);
        }
      } else {
        // For LinkedIn/Facebook, use old endpoint (not yet implemented)
        const requestBody: any = {
          platform: selectedPlatform,
          location,
          max_results: maxResults,
          save_immediately: false
        };

        if (selectedPlatform === 'linkedin') {
          requestBody.industry = industry;
          requestBody.job_titles = jobTitles.filter(t => t.trim() !== '');
          requestBody.company_size = companySize;
        }

        const response = await fetch(`${API_URL}/lead-generation/generate`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${token}`
          },
          body: JSON.stringify(requestBody)
        });

        if (response.ok) {
          const data = await response.json();
          setGeneratedLeads(data.leads || []);
          setProgress(100);
          setProgressMessage(`Generated ${data.count} leads successfully!`);
          fetchQuota(); // Refresh quota
        } else {
          const error = await response.json();
          setProgressMessage(`Error: ${error.detail || 'Failed to generate leads'}`);
        }
        setIsGenerating(false);
      }
    } catch (error) {
      console.error('Error generating leads:', error);
      setProgressMessage('Error generating leads');
      setIsGenerating(false);
    }
  };

  const handleSaveLeads = async () => {
    const leadsToSave = selectedLeads.size > 0
      ? generatedLeads.filter((_, index) => selectedLeads.has(index))
      : generatedLeads;

    try {
      const token = localStorage.getItem('access_token') || localStorage.getItem('token');
      // Using API_URL from lib/api
      const response = await fetch(`${API_URL}/lead-generation/save-leads`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify(leadsToSave)
      });

      if (response.ok) {
        const data = await response.json();
        alert(`Saved ${data.saved_count} leads successfully!`);
        setGeneratedLeads([]);
        setSelectedLeads(new Set());
        fetchQuota();
      }
    } catch (error) {
      console.error('Error saving leads:', error);
      alert('Error saving leads');
    }
  };

  const toggleLeadSelection = (index: number) => {
    const newSelected = new Set(selectedLeads);
    if (newSelected.has(index)) {
      newSelected.delete(index);
    } else {
      newSelected.add(index);
    }
    setSelectedLeads(newSelected);
  };

  const selectAllLeads = () => {
    if (selectedLeads.size === generatedLeads.length) {
      setSelectedLeads(new Set());
    } else {
      setSelectedLeads(new Set(generatedLeads.map((_, i) => i)));
    }
  };

  const addJobTitle = () => {
    setJobTitles([...jobTitles, '']);
  };

  const updateJobTitle = (index: number, value: string) => {
    const newTitles = [...jobTitles];
    newTitles[index] = value;
    setJobTitles(newTitles);
  };

  const removeJobTitle = (index: number) => {
    setJobTitles(jobTitles.filter((_, i) => i !== index));
  };

  return (
    <DashboardLayout>
      <div className="space-y-6 relative">
        {/* Header */}
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">Lead Generation</h1>
            <p className="text-gray-600 mt-1">Generate high-quality leads from multiple platforms</p>
            {currentPackage && (
              <p className="text-sm text-blue-600 mt-1">
                Current Plan: <span className="font-semibold">{currentPackage.name}</span>
              </p>
            )}
          </div>
        </div>

        {/* Organization Context Banner */}
        {organizationName && quota && (
          <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600">Generating leads for:</p>
                <p className="text-lg font-semibold text-gray-900">{organizationName}</p>
              </div>
              <div className="text-right">
                <p className="text-sm text-gray-600">Quota Status</p>
                <p className="text-lg font-semibold text-gray-900">
                  {quota.quota_used.toLocaleString()} / {quota.quota_limit.toLocaleString()} used
                </p>
                <p className="text-xs text-gray-500 mt-1">
                  {quota.quota_remaining.toLocaleString()} leads remaining
                </p>
              </div>
            </div>
          </div>
        )}

        {/* Quota Card */}
        {quota && (
          <Card>
            <CardContent className="pt-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-gray-600">Lead Generation Quota</p>
                  <p className="text-2xl font-bold text-gray-900 mt-1">
                    {quota.quota_remaining.toLocaleString()} / {quota.quota_limit.toLocaleString()}
                  </p>
                </div>
                <div className="w-48">
                  <div className="w-full bg-gray-200 rounded-full h-2">
                    <div
                      className={`h-2 rounded-full ${
                        quota.percentage_used > 90 ? 'bg-red-600' :
                        quota.percentage_used > 70 ? 'bg-yellow-600' :
                        'bg-green-600'
                      }`}
                      style={{ width: `${Math.min(quota.percentage_used, 100)}%` }}
                    ></div>
                  </div>
                  <p className="text-xs text-gray-500 mt-1">{quota.percentage_used.toFixed(1)}% used</p>
                </div>
              </div>
            </CardContent>
          </Card>
        )}

        {/* Generation Form */}
        <Card>
          <CardHeader>
            <CardTitle>Generate New Leads</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-6">
              {/* Platform Selection */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Select Platform
                </label>
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  {platforms.map((platform) => (
                    <button
                      key={platform.id}
                      onClick={() => platform.available && setSelectedPlatform(platform.id)}
                      disabled={!platform.available}
                      className={`p-4 border-2 rounded-lg text-left transition-all relative ${
                        selectedPlatform === platform.id
                          ? 'border-blue-600 bg-blue-50'
                          : platform.available
                          ? 'border-gray-200 hover:border-gray-300'
                          : 'border-gray-200 bg-gray-50 cursor-not-allowed'
                      }`}
                    >
                      <div className="flex items-start justify-between">
                        <h3 className="font-semibold text-gray-900">{platform.name}</h3>
                        {platform.beta && (
                          <span className="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium bg-purple-100 text-purple-800 border border-purple-200">
                            Beta
                          </span>
                        )}
                      </div>
                      <p className="text-sm text-gray-600 mt-1">{platform.description}</p>
                      {platform.requires_upgrade && (
                        <div className="mt-3">
                          <span className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-yellow-100 text-yellow-800">
                             Upgrade Required
                          </span>
                          <p className="text-xs text-gray-500 mt-2">
                            Upgrade your plan to access this platform
                          </p>
                        </div>
                      )}
                      {platform.available && (
                        <div className="mt-3">
                          <span className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-green-100 text-green-800">
                             Available
                          </span>
                        </div>
                      )}
                    </button>
                  ))}
                </div>
              </div>

              {/* Google Maps Filters */}
              {selectedPlatform === 'google_maps' && (
                <>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      <Briefcase className="inline h-4 w-4 mr-1" />
                      Business Type *
                    </label>
                    <input
                      type="text"
                      value={businessType}
                      onChange={(e) => setBusinessType(e.target.value)}
                      placeholder="e.g., restaurants, plumbers, software companies"
                      className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      <MapPin className="inline h-4 w-4 mr-1" />
                      Location *
                    </label>
                    <input
                      type="text"
                      value={location}
                      onChange={(e) => setLocation(e.target.value)}
                      placeholder="e.g., New York, NY or San Francisco, CA"
                      className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                    />
                  </div>
                </>
              )}

              {/* LinkedIn Filters */}
              {selectedPlatform === 'linkedin' && (
                <>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      <Building2 className="inline h-4 w-4 mr-1" />
                      Industry *
                    </label>
                    <select
                      value={industry}
                      onChange={(e) => setIndustry(e.target.value)}
                      className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                    >
                      <option value="">Select industry...</option>
                      <option value="Software">Software & Technology</option>
                      <option value="Finance">Finance & Banking</option>
                      <option value="Healthcare">Healthcare</option>
                      <option value="Retail">Retail & E-commerce</option>
                      <option value="Manufacturing">Manufacturing</option>
                      <option value="Consulting">Consulting</option>
                      <option value="Marketing">Marketing & Advertising</option>
                      <option value="Real Estate">Real Estate</option>
                    </select>
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      <MapPin className="inline h-4 w-4 mr-1" />
                      Location *
                    </label>
                    <input
                      type="text"
                      value={location}
                      onChange={(e) => setLocation(e.target.value)}
                      placeholder="e.g., San Francisco, CA"
                      className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Job Titles *
                    </label>
                    {jobTitles.map((title, index) => (
                      <div key={index} className="flex gap-2 mb-2">
                        <input
                          type="text"
                          value={title}
                          onChange={(e) => updateJobTitle(index, e.target.value)}
                          placeholder="e.g., CEO, CTO, Marketing Manager"
                          className="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                        />
                        {jobTitles.length > 1 && (
                          <Button
                            variant="outline"
                            onClick={() => removeJobTitle(index)}
                          >
                            <XCircle className="h-4 w-4" />
                          </Button>
                        )}
                      </div>
                    ))}
                    <Button variant="outline" onClick={addJobTitle} size="sm">
                      + Add Job Title
                    </Button>
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      <Users className="inline h-4 w-4 mr-1" />
                      Company Size
                    </label>
                    <select
                      value={companySize}
                      onChange={(e) => setCompanySize(e.target.value)}
                      className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                    >
                      <option value="">Any size</option>
                      <option value="1-10">1-10 employees</option>
                      <option value="11-50">11-50 employees</option>
                      <option value="51-200">51-200 employees</option>
                      <option value="201-500">201-500 employees</option>
                      <option value="501-1000">501-1000 employees</option>
                      <option value="1000+">1000+ employees</option>
                    </select>
                  </div>
                </>
              )}

              {/* Facebook Filters */}
              {selectedPlatform === 'facebook' && (
                <>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      <Briefcase className="inline h-4 w-4 mr-1" />
                      Business Type / Search Query *
                    </label>
                    <input
                      type="text"
                      value={businessType}
                      onChange={(e) => setBusinessType(e.target.value)}
                      placeholder="e.g., restaurants, coffee shops, gyms, hotels"
                      className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                    />
                    <p className="text-xs text-gray-500 mt-1">
                      Search for Facebook pages and businesses
                    </p>
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      <MapPin className="inline h-4 w-4 mr-1" />
                      Location *
                    </label>
                    <input
                      type="text"
                      value={location}
                      onChange={(e) => setLocation(e.target.value)}
                      placeholder="e.g., New York, NY or San Francisco, CA"
                      className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                    />
                    <p className="text-xs text-gray-500 mt-1">
                      City, state, or region to search in
                    </p>
                  </div>
                </>
              )}

              {/* Number of Leads */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Number of Leads to Generate
                </label>
                <input
                  type="number"
                  value={maxResults}
                  onChange={(e) => setMaxResults(Math.min(parseInt(e.target.value) || 50, 200))}
                  min="1"
                  max="200"
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                />
                <p className="text-sm text-gray-500 mt-1">
                  Maximum: 200 leads per request • Your quota: {quota?.quota_remaining.toLocaleString() || 0} remaining
                </p>
              </div>

              {/* Generate Button */}
              <Button
                onClick={hasAccess ? handleGenerateLeads : () => navigate('/packages')}
                disabled={isGenerating || !location || (selectedPlatform === 'google_maps' && !businessType) || (selectedPlatform === 'linkedin' && (!industry || jobTitles.filter(t => t.trim()).length === 0)) || (selectedPlatform === 'facebook' && !businessType)}
                className="w-full"
                size="lg"
              >
                {!hasAccess ? (
                  <>
                    <Lock className="h-5 w-5 mr-2" />
                    Upgrade to Generate Leads
                  </>
                ) : isGenerating ? (
                  <>
                    <Loader2 className="h-5 w-5 mr-2 animate-spin" />
                    Generating Leads...
                  </>
                ) : (
                  <>
                    <Search className="h-5 w-5 mr-2" />
                    Generate Leads
                  </>
                )}
              </Button>

              {/* Enhanced Progress Bar */}
              {isGenerating && (
                <div className="space-y-3 bg-gradient-to-r from-blue-50 to-indigo-50 p-4 rounded-lg border border-blue-200">
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-sm font-medium text-gray-700">Generating Leads...</span>
                    <span className="text-sm font-bold text-blue-600">{progress}%</span>
                  </div>
                  <div className="w-full bg-gray-200 rounded-full h-3 overflow-hidden shadow-inner">
                    <div
                      className="bg-gradient-to-r from-blue-500 to-indigo-600 h-3 rounded-full transition-all duration-500 ease-out relative overflow-hidden"
                      style={{ width: `${progress}%` }}
                    >
                      <div className="absolute inset-0 bg-white opacity-20 animate-pulse"></div>
                    </div>
                  </div>
                  <div className="flex items-center justify-center gap-2">
                    <Loader2 className="h-4 w-4 animate-spin text-blue-600" />
                    <p className="text-sm text-gray-600 text-center">{progressMessage}</p>
                  </div>
                </div>
              )}
            </div>
          </CardContent>
        </Card>

        {/* Results */}
        {generatedLeads.length > 0 && (
          <Card>
            <CardHeader>
              <div className="flex items-center justify-between">
                <CardTitle>Generated Leads ({generatedLeads.length})</CardTitle>
                <div className="flex gap-2">
                  <Button variant="outline" onClick={selectAllLeads} size="sm">
                    {selectedLeads.size === generatedLeads.length ? 'Deselect All' : 'Select All'}
                  </Button>
                  <Button onClick={handleSaveLeads} size="sm">
                    <Save className="h-4 w-4 mr-1" />
                    Save {selectedLeads.size > 0 ? `Selected (${selectedLeads.size})` : 'All'}
                  </Button>
                </div>
              </div>
            </CardHeader>
            <CardContent>
              <div className="overflow-x-auto">
                <table className="min-w-full divide-y divide-gray-200">
                  <thead className="bg-gray-50">
                    <tr>
                      <th className="px-6 py-3 text-left">
                        <input
                          type="checkbox"
                          checked={selectedLeads.size === generatedLeads.length}
                          onChange={selectAllLeads}
                          className="rounded"
                        />
                      </th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Name</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Email</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Company</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Phone</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Website</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Location</th>
                    </tr>
                  </thead>
                  <tbody className="bg-white divide-y divide-gray-200">
                    {generatedLeads.map((lead, index) => (
                      <tr key={index} className="hover:bg-gray-50">
                        <td className="px-6 py-4">
                          <input
                            type="checkbox"
                            checked={selectedLeads.has(index)}
                            onChange={() => toggleLeadSelection(index)}
                            className="rounded"
                          />
                        </td>
                        <td className="px-6 py-4">
                          <div className="text-sm font-medium text-gray-900">
                            {lead.first_name && lead.last_name 
                              ? `${lead.first_name} ${lead.last_name}`
                              : lead.first_name || lead.last_name || '-'}
                          </div>
                          {lead.job_title && (
                            <div className="text-sm text-gray-500">{lead.job_title}</div>
                          )}
                        </td>
                        <td className="px-6 py-4 text-sm text-gray-600">
                          {lead.email || '-'}
                          {lead.email_verified && (
                            <CheckCircle className="inline h-4 w-4 ml-1 text-green-600" />
                          )}
                        </td>
                        <td className="px-6 py-4 text-sm font-medium text-gray-900">{lead.company || '-'}</td>
                        <td className="px-6 py-4 text-sm text-gray-600">{lead.phone || '-'}</td>
                        <td className="px-6 py-4 text-sm text-gray-600">
                          {lead.website ? (
                            <a href={lead.website} target="_blank" rel="noopener noreferrer" className="text-blue-600 hover:underline">
                              {lead.website}
                            </a>
                          ) : '-'}
                        </td>
                        <td className="px-6 py-4 text-sm text-gray-600">{lead.city || lead.address || '-'}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </CardContent>
          </Card>
        )}

        {/* Upgrade Banner for Free Users */}
        {!hasAccess && (
          <Card className="border-blue-200 bg-gradient-to-r from-blue-50 to-purple-50">
            <CardContent className="pt-6">
              <div className="flex items-start gap-4">
                <div className="flex-shrink-0">
                  <div className="bg-gradient-to-r from-blue-500 to-purple-600 p-3 rounded-lg">
                    <Lock className="h-6 w-6 text-white" />
                  </div>
                </div>
                <div className="flex-1">
                  <h3 className="text-lg font-semibold text-gray-900 mb-2">
                    Upgrade to Unlock Lead Generation
                  </h3>
                  <p className="text-sm text-gray-600 mb-4">
                    Get access to powerful lead generation features including Google Maps Scraping, Facebook Scraping, Email Verification, and Bulk Lead Export.
                  </p>
                  <div className="flex flex-wrap gap-2">
                    <Button
                      size="sm"
                      className="bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-700 hover:to-purple-700"
                      onClick={() => navigate('/packages')}
                    >
                      <Sparkles className="h-4 w-4 mr-2" />
                      View Packages
                    </Button>
                    {currentPackage && (
                      <span className="inline-flex items-center px-3 py-1 rounded-full text-sm font-medium bg-yellow-100 text-yellow-800">
                        Current: {currentPackage.name}
                      </span>
                    )}
                  </div>
                </div>
              </div>
            </CardContent>
          </Card>
        )}
      </div>

      {/* Toast Notification */}
      {showToast && (
        <Toast
          message={toastMessage}
          type={toastType}
          onClose={() => setShowToast(false)}
          duration={5000}
        />
      )}
    </DashboardLayout>
  );
}
