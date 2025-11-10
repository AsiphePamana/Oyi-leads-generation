#!/bin/bash

# Script to fix hardcoded localhost URLs in frontend pages
# Replaces: const apiBaseUrl = import.meta.env.VITE_API_URL || 'http://localhost:8000';
# With: API_URL (imported from '../lib/api')

echo "🔧 Fixing hardcoded URLs in frontend pages..."

# Function to add import and replace apiBaseUrl with API_URL
fix_file() {
    local file=$1
    echo "Processing: $file"
    
    # Check if file already has import
    if ! grep -q "import.*API_URL.*from.*lib/api" "$file"; then
        # Add import after existing imports
        sed -i "/^import.*from/a import { API_URL, API_BASE_URL } from '../lib/api';" "$file"
        echo "  ✓ Added API_URL import"
    fi
    
    # Replace all instances of const apiBaseUrl = ...
    sed -i "s|const apiBaseUrl = import\.meta\.env\.VITE_API_URL \|\| 'http://localhost:8000';|// Using API_URL from lib/api|g" "$file"
    
    # Replace ${apiBaseUrl}/api/v1/ with ${API_URL}/
    sed -i "s|\${apiBaseUrl}/api/v1/|\${API_URL}/|g" "$file"
    
    # Replace ${apiBaseUrl} with ${API_BASE_URL} (for cases without /api/v1)
    sed -i "s|\${apiBaseUrl}|\${API_BASE_URL}|g" "$file"
    
    echo "  ✓ Replaced hardcoded URLs"
}

# Fix each file
fix_file "frontend/src/pages/Settings.tsx"
fix_file "frontend/src/pages/Organizations.tsx"
fix_file "frontend/src/pages/LeadGeneration.tsx"
fix_file "frontend/src/pages/PackageManagement.tsx"
fix_file "frontend/src/pages/Leads.tsx"
fix_file "frontend/src/pages/Campaigns.tsx"

echo "✅ All files fixed!"
echo ""
echo "Next steps:"
echo "1. Review changes: git diff"
echo "2. Test locally: npm run build"
echo "3. Commit: git add . && git commit -m 'Fix: Replace hardcoded URLs with API_URL config'"
echo "4. Push: git push origin main"
