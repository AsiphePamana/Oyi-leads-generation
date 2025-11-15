/**
 * User Type Definitions
 * Includes package and access control information
 */

export interface PackageFeatures {
  google_maps_scraping: boolean;
  linkedin_scraping: boolean;
  facebook_scraping: boolean;
  ai_email_generation: boolean;
  ai_response_analysis: boolean;
  ai_lead_scoring: boolean;
}

export interface PackageQuotas {
  lead_generation_limit: number;
  email_sending_limit: number;
  team_members_limit: number;
  campaigns_limit: number;
}

export interface UserPackage {
  id: number;
  name: string;
  display_name: string;
  is_trial: boolean;
  features: PackageFeatures;
  quotas: PackageQuotas;
}

export interface PendingPackageRequest {
  id: number;
  package_name: string;
  requested_at: string;
}

export interface User {
  id: number;
  email: string;
  first_name: string;
  last_name: string;
  company_name?: string;
  role: string;
  is_active: boolean;
  is_superuser: boolean;
  
  // Package-related fields (from /api/v1/auth/me)
  has_approved_package: boolean;
  package: UserPackage | null;
  pending_package_request: PendingPackageRequest | null;
  requires_package_selection: boolean;
}

export interface UserCreate {
  email: string;
  password: string;
  first_name: string;
  last_name: string;
  company_name?: string;
  role?: string;
}

export interface UserLogin {
  email: string;
  password: string;
}

export interface AuthToken {
  access_token: string;
  token_type: string;
}

export interface AuthContextType {
  user: User | null;
  loading: boolean;
  login: (email: string, password: string) => Promise<User>;
  logout: () => void;
  register: (email: string, password: string, firstName?: string, lastName?: string, companyName?: string) => Promise<void>;
  refreshUser: () => Promise<any>;
  sessionExpiresAt: Date | null;
}
