import React, { useState, useEffect, useRef } from 'react';
import useSessionKeepalive from '../hooks/useSessionKeepalive';
import { useNavigate } from 'react-router-dom';
import { DashboardLayout } from '../components/layout/DashboardLayout';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/Card';
import { Button } from '../components/ui/Button';
import { Toast } from '../components/ui/Toast';
import { SessionIndicator } from '../components/SessionIndicator';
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
  const tokenRefreshIntervalRef = useRef<NodeJS.Timeout | null>(null);
  
  // Session keepalive integration
  const { startKeepalive, stopKeepalive } = useSessionKeepalive({
    interval: 5 * 60 * 1000, // 5 minutes
    onKeepaliveSuccess: () => console.log('🔄 Session extended during lead generation'),
    onKeepaliveError: (error) => console.error('❌ Session keepalive failed:', error)
  });
  
  useEffect(() => {
    fetchOrganization();
    fetchPlatforms();
    fetchQuota();
  }, []);

  // Cleanup WebSocket and intervals on component unmount
  useEffect(() => {
    return () => {
      if (wsConnection && wsConnection.readyState === WebSocket.OPEN) {
        wsConnection.close();
      }
      stopKeepalive();
      
      // Clear token refresh interval if exists
      if (tokenRefreshIntervalRef.current) {
        clearInterval(tokenRefreshIntervalRef.current);
        tokenRefreshIntervalRef.current = null;
      }
    };
  }, [wsConnection, stopKeepalive]);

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
      
      // Ensure token is refreshed periodically during WebSocket operation
      const wsTokenRefreshInterval = setInterval(() => {
        const token = localStorage.getItem('access_token') || localStorage.getItem('token');
        fetch(`${API_URL}/auth/me`, {
          headers: { 'Authorization': `Bearer ${token}` }
        }).then(() => {
          console.log('🔄 Token refreshed during WebSocket operation');
        }).catch(err => {
          console.error('❌ Token refresh failed:', err);
        });
      }, 5 * 60 * 1000); // Every 5 minutes
      
      // Store interval ID in ref for cleanup
      if (tokenRefreshIntervalRef.current) {
        clearInterval(tokenRefreshIntervalRef.current);
      }
      tokenRefreshIntervalRef.current = wsTokenRefreshInterval;
      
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
          stopKeepalive();
          
          // Clear token refresh interval
          if (tokenRefreshIntervalRef.current) {
            clearInterval(tokenRefreshIntervalRef.current);
            tokenRefreshIntervalRef.current = null;
          }
          
          ws.close();
        }
        else if (data.type === 'error') {
          console.error('❌ WebSocket error message:', data.message);
          setProgressMessage(`Error: ${data.message}`);
          setToastMessage(`❌ ${data.message}`);
          setToastType('error');
          setShowToast(true);
          setIsGenerating(false);
          stopKeepalive();
          
          // Clear token refresh interval
          if (tokenRefreshIntervalRef.current) {
            clearInterval(tokenRefreshIntervalRef.current);
            tokenRefreshIntervalRef.current = null;
          }
          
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
          stopKeepalive();
          
          // Clear token refresh interval
          if (tokenRefreshIntervalRef.current) {
            clearInterval(tokenRefreshIntervalRef.current);
            tokenRefreshIntervalRef.current = null;
          }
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
            
            // Clear token refresh interval
            if (tokenRefreshIntervalRef.current) {
              clearInterval(tokenRefreshIntervalRef.current);
              tokenRefreshIntervalRef.current = null;
            }
            
            stopKeepalive();
            setProgress(100);
            
            // Use actual leads_created from result object
            const leadsCreated = data.result?.leads_created || 0;
            const enriched = data.result?.enriched || data.result?.leads_with_emails || leadsCreated;
            
            setProgressMessage(
              `✅ Lead generation completed! Successfully generated ${leadsCreated} new leads ` +
              `(${enriched} with emails). Redirecting to Campaigns page...`
            );
            
            // Show success toast
            setToastMessage(`✅ Success! Generated ${leadsCreated} new leads with ${enriched} verified emails!`);
            setToastType('success');
            setShowToast(true);
            
            // Redirect to campaigns after 3 seconds
            setTimeout(() => {
              navigate('/campaigns');
            }, 3000);
            
            setIsGenerating(false);
          } else if (data.status === 'failed') {
            clearInterval(pollInterval);
            pollingIntervalRef.current = null;
            setProgressMessage(`Error: ${data.error || 'Lead generation failed'}`);
            setToastMessage(`❌ ${data.error || 'Lead generation failed'}`);
            setToastType('error');
            setShowToast(true);
            setIsGenerating(false);
            stopKeepalive();
            
            // Clear token refresh interval
            if (tokenRefreshIntervalRef.current) {
              clearInterval(tokenRefreshIntervalRef.current);
              tokenRefreshIntervalRef.current = null;
            }
          }
        } else {
          console.error('Error fetching task status:', await response.text());
        }
      } catch (error) {
        console.error('Error polling task status:', error);
      }
    }, 5000); // Poll every 5 seconds
    
    pollingIntervalRef.current = pollInterval;
  };

  const handleGenerateLeads = async () => {
    setIsGenerating(true);
    setProgress(0);
    
    // Start session keepalive to prevent timeout during long operation
    startKeepalive();
    
    // Additional token refresh as backup (every 10 minutes)
    if (tokenRefreshIntervalRef.current) {
      clearInterval(tokenRefreshIntervalRef.current);
    }
    
    tokenRefreshIntervalRef.current = setInterval(() => {
      const token = localStorage.getItem('access_token') || localStorage.getItem('token');
      // Simple API call to refresh token
      fetch(`${API_URL}/auth/me`, {
        headers: { 'Authorization': `Bearer ${token}` }
      }).then(response => {
        console.log('🔄 Token refresh heartbeat successful');
      }).catch(err => {
        console.error('❌ Token refresh heartbeat failed:', err);
      });
    }, 10 * 60 * 1000); // 10 minutes
    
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
          stopKeepalive();
          
          // Clear token refresh interval
          if (tokenRefreshIntervalRef.current) {
            clearInterval(tokenRefreshIntervalRef.current);
            tokenRefreshIntervalRef.current = null;
          }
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
          stopKeepalive();
          
          // Clear token refresh interval
          if (tokenRefreshIntervalRef.current) {
            clearInterval(tokenRefreshIntervalRef.current);
            tokenRefreshIntervalRef.current = null;
          }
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
          stopKeepalive();
          
          // Clear token refresh interval
          if (tokenRefreshIntervalRef.current) {
            clearInterval(tokenRefreshIntervalRef.current);
            tokenRefreshIntervalRef.current = null;
          }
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
        stopKeepalive();
          
        // Clear token refresh interval
        if (tokenRefreshIntervalRef.current) {
          clearInterval(tokenRefreshIntervalRef.current);
          tokenRefreshIntervalRef.current = null;
        }
      }
    } catch (error) {
      console.error('Error generating leads:', error);
      setProgressMessage('Error generating leads');
      setIsGenerating(false);
      stopKeepalive();
      
      // Clear token refresh interval
      if (tokenRefreshIntervalRef.current) {
        clearInterval(tokenRefreshIntervalRef.current);
        tokenRefreshIntervalRef.current = null;
      }
    }
  };

  // ... other methods remain unchanged

  return (
    <DashboardLayout>
      {/* Session status indicator */}
      <div className="flex justify-end mb-4">
        <SessionIndicator />
      </div>
      
      {/* Rest of your component JSX */}
      {/* ... */}
      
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
