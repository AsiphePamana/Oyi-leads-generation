/**
 * Frontend Validation Utilities
 * Validates data before sending to API to improve UX and reduce unnecessary API calls
 */

/**
 * Validate email format
 */
export const isValidEmail = (email: string): boolean => {
  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
  return emailRegex.test(email);
};

/**
 * Extract domain from email
 */
export const extractDomain = (email: string): string => {
  const parts = email.split('@');
  return parts.length === 2 ? parts[1].toLowerCase() : '';
};

/**
 * Validate if two emails have the same domain
 */
export const hasSameDomain = (email1: string, email2: string): boolean => {
  const domain1 = extractDomain(email1);
  const domain2 = extractDomain(email2);
  return domain1 === domain2 && domain1 !== '';
};

/**
 * Validate team member email against admin email
 * Returns error message if invalid, null if valid
 */
export const validateTeamMemberEmail = (
  memberEmail: string,
  adminEmail: string
): string | null => {
  // Check if email is valid
  if (!isValidEmail(memberEmail)) {
    return 'Please enter a valid email address';
  }

  // Check if domains match
  if (!hasSameDomain(memberEmail, adminEmail)) {
    const adminDomain = extractDomain(adminEmail);
    return `Team member must use the same email domain (@${adminDomain})`;
  }

  return null;
};

/**
 * Validate password strength
 */
export const validatePassword = (password: string): {
  isValid: boolean;
  errors: string[];
} => {
  const errors: string[] = [];

  if (password.length < 8) {
    errors.push('Password must be at least 8 characters long');
  }

  if (!/[A-Z]/.test(password)) {
    errors.push('Password must contain at least one uppercase letter');
  }

  if (!/[a-z]/.test(password)) {
    errors.push('Password must contain at least one lowercase letter');
  }

  if (!/[0-9]/.test(password)) {
    errors.push('Password must contain at least one number');
  }

  if (!/[!@#$%^&*(),.?":{}|<>]/.test(password)) {
    errors.push('Password must contain at least one special character');
  }

  return {
    isValid: errors.length === 0,
    errors
  };
};

/**
 * Validate required fields
 */
export const validateRequired = (
  value: string | number | null | undefined,
  fieldName: string
): string | null => {
  if (value === null || value === undefined || value === '') {
    return `${fieldName} is required`;
  }
  return null;
};

/**
 * Validate string length
 */
export const validateLength = (
  value: string,
  min: number,
  max: number,
  fieldName: string
): string | null => {
  if (value.length < min) {
    return `${fieldName} must be at least ${min} characters`;
  }
  if (value.length > max) {
    return `${fieldName} must be no more than ${max} characters`;
  }
  return null;
};

/**
 * Validate phone number format
 */
export const isValidPhone = (phone: string): boolean => {
  // Simple validation - adjust based on requirements
  const phoneRegex = /^[+]?[(]?[0-9]{1,4}[)]?[-\s.]?[(]?[0-9]{1,4}[)]?[-\s.]?[0-9]{1,9}$/;
  return phoneRegex.test(phone);
};

/**
 * Validate URL format
 */
export const isValidUrl = (url: string): boolean => {
  try {
    new URL(url);
    return true;
  } catch {
    return false;
  }
};

/**
 * Validate number range
 */
export const validateNumberRange = (
  value: number,
  min: number,
  max: number,
  fieldName: string
): string | null => {
  if (value < min) {
    return `${fieldName} must be at least ${min}`;
  }
  if (value > max) {
    return `${fieldName} must be no more than ${max}`;
  }
  return null;
};

/**
 * Validate file type
 */
export const validateFileType = (
  file: File,
  allowedTypes: string[]
): string | null => {
  const fileExtension = file.name.split('.').pop()?.toLowerCase();
  
  if (!fileExtension || !allowedTypes.includes(fileExtension)) {
    return `File type must be one of: ${allowedTypes.join(', ')}`;
  }
  
  return null;
};

/**
 * Validate file size
 */
export const validateFileSize = (
  file: File,
  maxSizeMB: number
): string | null => {
  const maxSizeBytes = maxSizeMB * 1024 * 1024;
  
  if (file.size > maxSizeBytes) {
    return `File size must be less than ${maxSizeMB}MB`;
  }
  
  return null;
};

/**
 * Sanitize input to prevent XSS
 */
export const sanitizeInput = (input: string): string => {
  return input
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#x27;')
    .replace(/\//g, '&#x2F;');
};

/**
 * Validate form data
 */
export interface ValidationRule {
  field: string;
  value: any;
  rules: {
    required?: boolean;
    email?: boolean;
    minLength?: number;
    maxLength?: number;
    min?: number;
    max?: number;
    custom?: (value: any) => string | null;
  };
}

export const validateForm = (rules: ValidationRule[]): Record<string, string> => {
  const errors: Record<string, string> = {};

  for (const rule of rules) {
    const { field, value, rules: fieldRules } = rule;

    // Required check
    if (fieldRules.required) {
      const error = validateRequired(value, field);
      if (error) {
        errors[field] = error;
        continue;
      }
    }

    // Skip other validations if value is empty and not required
    if (!value && !fieldRules.required) {
      continue;
    }

    // Email validation
    if (fieldRules.email && !isValidEmail(value)) {
      errors[field] = 'Please enter a valid email address';
      continue;
    }

    // Length validation
    if (typeof value === 'string') {
      if (fieldRules.minLength && value.length < fieldRules.minLength) {
        errors[field] = `${field} must be at least ${fieldRules.minLength} characters`;
        continue;
      }
      if (fieldRules.maxLength && value.length > fieldRules.maxLength) {
        errors[field] = `${field} must be no more than ${fieldRules.maxLength} characters`;
        continue;
      }
    }

    // Number range validation
    if (typeof value === 'number') {
      if (fieldRules.min !== undefined && value < fieldRules.min) {
        errors[field] = `${field} must be at least ${fieldRules.min}`;
        continue;
      }
      if (fieldRules.max !== undefined && value > fieldRules.max) {
        errors[field] = `${field} must be no more than ${fieldRules.max}`;
        continue;
      }
    }

    // Custom validation
    if (fieldRules.custom) {
      const error = fieldRules.custom(value);
      if (error) {
        errors[field] = error;
      }
    }
  }

  return errors;
};
