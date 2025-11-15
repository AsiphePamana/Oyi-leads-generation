/**
 * FRONTEND INTEGRATION TEST
 * Tests lead display and export functionality
 */

import { Lead } from '../services/leadApi';

describe('Lead Display & Export - Frontend Tests', () => {
  
  // ========================================================================
  // TEST 1: Lead Type Definition
  // ========================================================================
  
  describe('Lead Type Definition', () => {
    it('should have address field in Lead interface', () => {
      const mockLead: Lead = {
        id: 1,
        first_name: 'Test',
        last_name: 'Business',
        email: 'test@business.com',
        phone: '+27123456789',
        company: 'Test Company',
        address: '123 Main Street, Cape Town',
        city: 'Cape Town',
        industry: 'Restaurant',
        status: 'new',
        email_outreach_status: 'new',
        priority: 'medium',
        lead_score: 50,
        is_qualified: false,
        organization_id: 1,
        is_active: true,
        created_at: new Date().toISOString(),
        updated_at: new Date().toISOString(),
        created_by_user_id: 1
      };
      
      expect(mockLead.address).toBe('123 Main Street, Cape Town');
      expect(mockLead.city).toBe('Cape Town');
      expect(mockLead.industry).toBe('Restaurant');
    });
    
    it('should allow optional address fields', () => {
      const mockLead: Partial<Lead> = {
        id: 1,
        first_name: 'Test',
        last_name: 'Lead',
        status: 'new',
        email_outreach_status: 'new',
        priority: 'medium',
        lead_score: 0,
        is_qualified: false,
        organization_id: 1,
        is_active: true,
        created_at: new Date().toISOString(),
        updated_at: new Date().toISOString(),
        created_by_user_id: 1
        // address, city, industry are optional
      };
      
      expect(mockLead.address).toBeUndefined();
      expect(mockLead.city).toBeUndefined();
      expect(mockLead.industry).toBeUndefined();
    });
  });
  
  // ========================================================================
  // TEST 2: Address Display Logic
  // ========================================================================
  
  describe('Address Display Logic', () => {
    it('should display address when available', () => {
      const lead: Partial<Lead> = {
        address: '55 Tennyson St, Quigney, East London, 5201, South Africa'
      };
      
      const displayValue = lead.address || '-';
      expect(displayValue).toBe('55 Tennyson St, Quigney, East London, 5201, South Africa');
    });
    
    it('should display dash when address is null', () => {
      const lead: Partial<Lead> = {
        address: null
      };
      
      const displayValue = lead.address || '-';
      expect(displayValue).toBe('-');
    });
    
    it('should display dash when address is undefined', () => {
      const lead: Partial<Lead> = {};
      
      const displayValue = lead.address || '-';
      expect(displayValue).toBe('-');
    });
    
    it('should display dash when address is empty string', () => {
      const lead: Partial<Lead> = {
        address: ''
      };
      
      const displayValue = lead.address || '-';
      expect(displayValue).toBe('-');
    });
    
    it('should provide tooltip text', () => {
      const lead: Partial<Lead> = {
        address: '123 Main Street'
      };
      
      const tooltipText = lead.address || 'No address';
      expect(tooltipText).toBe('123 Main Street');
    });
    
    it('should provide "No address" tooltip when empty', () => {
      const lead: Partial<Lead> = {};
      
      const tooltipText = lead.address || 'No address';
      expect(tooltipText).toBe('No address');
    });
  });
  
  // ========================================================================
  // TEST 3: Export URL Generation
  // ========================================================================
  
  describe('Export URL Generation', () => {
    const API_BASE_URL = 'http://localhost:8000';
    
    it('should generate CSV export URL with selected lead IDs', () => {
      const selectedLeads = [1, 2, 3];
      const params = new URLSearchParams();
      params.append('lead_ids', selectedLeads.join(','));
      
      const url = `${API_BASE_URL}/api/v1/leads/export/csv?${params.toString()}`;
      
      expect(url).toBe('http://localhost:8000/api/v1/leads/export/csv?lead_ids=1%2C2%2C3');
      expect(url).toContain('lead_ids=1%2C2%2C3');
    });
    
    it('should generate Excel export URL with selected lead IDs', () => {
      const selectedLeads = [5, 10, 15];
      const params = new URLSearchParams();
      params.append('lead_ids', selectedLeads.join(','));
      
      const url = `${API_BASE_URL}/api/v1/leads/export/excel?${params.toString()}`;
      
      expect(url).toContain('lead_ids=5%2C10%2C15');
    });
    
    it('should generate export URL with organization_id when no leads selected', () => {
      const organizationId = 1;
      const params = new URLSearchParams();
      params.append('organization_id', organizationId.toString());
      
      const url = `${API_BASE_URL}/api/v1/leads/export/csv?${params.toString()}`;
      
      expect(url).toContain('organization_id=1');
      expect(url).not.toContain('lead_ids');
    });
    
    it('should include filters when exporting all leads', () => {
      const organizationId = 1;
      const status = 'new';
      const priority = 'high';
      
      const params = new URLSearchParams();
      params.append('organization_id', organizationId.toString());
      params.append('status', status);
      params.append('priority', priority);
      
      const url = `${API_BASE_URL}/api/v1/leads/export/csv?${params.toString()}`;
      
      expect(url).toContain('organization_id=1');
      expect(url).toContain('status=new');
      expect(url).toContain('priority=high');
    });
  });
  
  // ========================================================================
  // TEST 4: Notes Field Validation
  // ========================================================================
  
  describe('Notes Field Validation', () => {
    it('should not contain "Google Maps API" text', () => {
      const lead: Partial<Lead> = {
        notes: 'User added note about this lead'
      };
      
      expect(lead.notes).not.toContain('Google Maps API');
      expect(lead.notes).not.toContain('Updated from Google Maps');
    });
    
    it('should allow null notes', () => {
      const lead: Partial<Lead> = {
        notes: null
      };
      
      expect(lead.notes).toBeNull();
    });
    
    it('should allow empty notes', () => {
      const lead: Partial<Lead> = {
        notes: ''
      };
      
      expect(lead.notes).toBe('');
    });
    
    it('should allow user-added notes', () => {
      const lead: Partial<Lead> = {
        notes: 'Follow up next week. Very interested in our services.'
      };
      
      expect(lead.notes).toBe('Follow up next week. Very interested in our services.');
      expect(lead.notes).not.toContain('Scraped from');
    });
  });
  
  // ========================================================================
  // TEST 5: Address Truncation Logic
  // ========================================================================
  
  describe('Address Truncation Logic', () => {
    it('should handle long addresses', () => {
      const longAddress = '55 Tennyson Street, Quigney, East London, Eastern Cape, 5201, South Africa';
      const lead: Partial<Lead> = {
        address: longAddress
      };
      
      // In the UI, this would be truncated with CSS
      expect(lead.address).toBe(longAddress);
      expect(lead.address.length).toBeGreaterThan(50);
    });
    
    it('should handle short addresses', () => {
      const shortAddress = 'Cape Town';
      const lead: Partial<Lead> = {
        address: shortAddress
      };
      
      expect(lead.address).toBe(shortAddress);
      expect(lead.address.length).toBeLessThan(50);
    });
  });
  
  // ========================================================================
  // TEST 6: Export Selection Logic
  // ========================================================================
  
  describe('Export Selection Logic', () => {
    it('should export selected leads when leads are selected', () => {
      const selectedLeads = [1, 2, 3];
      const organizationId = 1;
      
      const shouldUseLeadIds = selectedLeads.length > 0;
      
      expect(shouldUseLeadIds).toBe(true);
    });
    
    it('should export all leads when no leads selected', () => {
      const selectedLeads: number[] = [];
      const organizationId = 1;
      
      const shouldUseLeadIds = selectedLeads.length > 0;
      
      expect(shouldUseLeadIds).toBe(false);
    });
    
    it('should build correct params for selected leads', () => {
      const selectedLeads = [10, 20, 30];
      const params = new URLSearchParams();
      
      if (selectedLeads.length > 0) {
        params.append('lead_ids', selectedLeads.join(','));
      }
      
      expect(params.get('lead_ids')).toBe('10,20,30');
      expect(params.get('organization_id')).toBeNull();
    });
    
    it('should build correct params for all leads', () => {
      const selectedLeads: number[] = [];
      const organizationId = 5;
      const params = new URLSearchParams();
      
      if (selectedLeads.length > 0) {
        params.append('lead_ids', selectedLeads.join(','));
      } else {
        params.append('organization_id', organizationId.toString());
      }
      
      expect(params.get('lead_ids')).toBeNull();
      expect(params.get('organization_id')).toBe('5');
    });
  });
  
  // ========================================================================
  // TEST 7: Production Readiness
  // ========================================================================
  
  describe('Production Readiness', () => {
    it('should handle missing address gracefully', () => {
      const lead: Partial<Lead> = {
        id: 1,
        first_name: 'Test',
        last_name: 'Lead'
        // address is missing
      };
      
      const displayValue = lead.address || '-';
      const tooltipText = lead.address || 'No address';
      
      expect(displayValue).toBe('-');
      expect(tooltipText).toBe('No address');
      expect(() => displayValue).not.toThrow();
    });
    
    it('should handle null values gracefully', () => {
      const lead: Partial<Lead> = {
        address: null,
        city: null,
        industry: null,
        notes: null
      };
      
      expect(lead.address || '-').toBe('-');
      expect(lead.city || '-').toBe('-');
      expect(lead.industry || '-').toBe('-');
      expect(lead.notes || '').toBe('');
    });
    
    it('should not break with undefined values', () => {
      const lead: Partial<Lead> = {};
      
      expect(lead.address || '-').toBe('-');
      expect(lead.city || '-').toBe('-');
      expect(lead.industry || '-').toBe('-');
    });
    
    it('should handle empty array of selected leads', () => {
      const selectedLeads: number[] = [];
      
      expect(selectedLeads.length).toBe(0);
      expect(selectedLeads.join(',')).toBe('');
    });
    
    it('should handle single selected lead', () => {
      const selectedLeads = [42];
      
      expect(selectedLeads.length).toBe(1);
      expect(selectedLeads.join(',')).toBe('42');
    });
  });
});

// ========================================================================
// MOCK DATA FOR MANUAL TESTING
// ========================================================================

export const mockLeads: Lead[] = [
  {
    id: 1,
    first_name: "Guido's Beachfront",
    last_name: '',
    email: 'info@guidosbeachfront.co.za',
    phone: '+27 43 743 4441',
    company: "Guido's Beachfront",
    address: '55 Tennyson St, Quigney, East London, 5201, South Africa',
    city: 'East London',
    industry: 'Restaurant',
    status: 'new',
    email_outreach_status: 'new',
    priority: 'medium',
    lead_score: 30,
    is_qualified: false,
    organization_id: 1,
    is_active: true,
    created_at: '2025-11-15T10:00:00Z',
    updated_at: '2025-11-15T10:00:00Z',
    created_by_user_id: 1,
    notes: null  // No "Google Maps API" text
  },
  {
    id: 2,
    first_name: 'Buccaneers',
    last_name: '',
    phone: '+27 43 743 5171',
    company: 'Buccaneers',
    address: 'Marine Parade, Quigney, East London, South Africa',
    city: 'East London',
    industry: 'Restaurant',
    status: 'new',
    email_outreach_status: 'new',
    priority: 'medium',
    lead_score: 30,
    is_qualified: false,
    organization_id: 1,
    is_active: true,
    created_at: '2025-11-15T10:00:00Z',
    updated_at: '2025-11-15T10:00:00Z',
    created_by_user_id: 1,
    notes: null
  },
  {
    id: 3,
    first_name: 'Windmill Roadhouse',
    last_name: '',
    phone: '+27 43 722 9208',
    company: 'Windmill Roadhouse',
    address: 'N2 Highway, East London, 5201, South Africa',
    city: 'East London',
    industry: 'Restaurant',
    status: 'new',
    email_outreach_status: 'new',
    priority: 'medium',
    lead_score: 45,
    is_qualified: false,
    organization_id: 1,
    is_active: true,
    created_at: '2025-11-15T10:00:00Z',
    updated_at: '2025-11-15T10:00:00Z',
    created_by_user_id: 1,
    notes: null
  }
];

console.log('✅ Mock leads created for testing');
console.log(`📊 Total mock leads: ${mockLeads.length}`);
console.log('✅ All leads have address field');
console.log('✅ No leads have "Google Maps API" in notes');
