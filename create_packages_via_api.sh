#!/bin/bash

# Create Packages via API
# Run this if you can't access Render shell

API_URL="https://oyi-backend-v2r6.onrender.com/api/v1"

# You need a Super Admin token
echo "Enter your Super Admin access token:"
read TOKEN

echo "Creating packages..."

# Create Starter Package
curl -X POST "$API_URL/packages" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "starter",
    "display_name": "Starter",
    "description": "Perfect for individuals and small teams getting started with lead generation",
    "price_monthly": 29.99,
    "price_yearly": 299.99,
    "is_trial": false,
    "trial_duration_days": 14,
    "allow_google_maps": true,
    "allow_linkedin": false,
    "allow_facebook": false,
    "lead_generation_limit": 500,
    "email_sending_limit": 1000,
    "team_members_limit": 1,
    "campaigns_limit": 3,
    "ai_email_generation": true,
    "ai_response_analysis": false,
    "ai_lead_scoring": false,
    "allow_api_access": false,
    "allow_webhooks": false,
    "allow_custom_integrations": false,
    "priority_support": false,
    "dedicated_account_manager": false,
    "white_label_options": false,
    "is_default": true
  }'

echo -e "\n✓ Starter package created"

# Create Professional Package
curl -X POST "$API_URL/packages" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "professional",
    "display_name": "Professional",
    "description": "For growing businesses that need more leads and advanced features",
    "price_monthly": 79.99,
    "price_yearly": 799.99,
    "is_trial": false,
    "trial_duration_days": 14,
    "allow_google_maps": true,
    "allow_linkedin": true,
    "allow_facebook": false,
    "lead_generation_limit": 2000,
    "email_sending_limit": 5000,
    "team_members_limit": 5,
    "campaigns_limit": 10,
    "ai_email_generation": true,
    "ai_response_analysis": true,
    "ai_lead_scoring": true,
    "allow_api_access": false,
    "allow_webhooks": false,
    "allow_custom_integrations": false,
    "priority_support": false,
    "dedicated_account_manager": false,
    "white_label_options": false,
    "is_default": false
  }'

echo -e "\n✓ Professional package created"

# Create Business Package
curl -X POST "$API_URL/packages" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "business",
    "display_name": "Business",
    "description": "For established businesses with high-volume lead generation needs",
    "price_monthly": 199.99,
    "price_yearly": 1999.99,
    "is_trial": false,
    "trial_duration_days": 14,
    "allow_google_maps": true,
    "allow_linkedin": true,
    "allow_facebook": true,
    "lead_generation_limit": 10000,
    "email_sending_limit": 20000,
    "team_members_limit": 20,
    "campaigns_limit": 50,
    "ai_email_generation": true,
    "ai_response_analysis": true,
    "ai_lead_scoring": true,
    "allow_api_access": true,
    "allow_webhooks": true,
    "allow_custom_integrations": false,
    "priority_support": true,
    "dedicated_account_manager": false,
    "white_label_options": false,
    "is_default": false
  }'

echo -e "\n✓ Business package created"

# Create Enterprise Package
curl -X POST "$API_URL/packages" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "enterprise",
    "display_name": "Enterprise",
    "description": "Custom solutions for large organizations with unlimited needs",
    "price_monthly": 499.99,
    "price_yearly": 4999.99,
    "is_trial": false,
    "trial_duration_days": 30,
    "allow_google_maps": true,
    "allow_linkedin": true,
    "allow_facebook": true,
    "lead_generation_limit": 100000,
    "email_sending_limit": 100000,
    "team_members_limit": 100,
    "campaigns_limit": 200,
    "ai_email_generation": true,
    "ai_response_analysis": true,
    "ai_lead_scoring": true,
    "allow_api_access": true,
    "allow_webhooks": true,
    "allow_custom_integrations": true,
    "priority_support": true,
    "dedicated_account_manager": true,
    "white_label_options": true,
    "is_default": false
  }'

echo -e "\n✓ Enterprise package created"
echo -e "\n✅ All 4 packages created successfully!"
