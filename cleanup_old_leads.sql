-- Script to clean up old "Results Contact" leads from database
-- These were created with the old buggy logic

-- First, check how many "Results Contact" leads exist
SELECT COUNT(*) as total_results_contact_leads
FROM leads
WHERE first_name = 'Results' OR company = 'Results';

-- View the leads to confirm before deletion
SELECT id, first_name, last_name, company, email, phone, created_at
FROM leads
WHERE first_name = 'Results' OR company = 'Results'
ORDER BY created_at DESC
LIMIT 20;

-- UNCOMMENT THE LINE BELOW TO DELETE THESE LEADS (after confirming above)
-- DELETE FROM leads WHERE first_name = 'Results' OR company = 'Results';

-- After deletion, verify
-- SELECT COUNT(*) FROM leads WHERE first_name = 'Results' OR company = 'Results';
