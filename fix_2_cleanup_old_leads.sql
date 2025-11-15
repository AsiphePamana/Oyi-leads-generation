-- FIX 2: Clean Up Old Leads with "Google Maps API" in Notes
-- This script removes technical information from existing leads

-- Check how many leads need cleaning
SELECT COUNT(*) as leads_to_clean
FROM leads 
WHERE notes LIKE '%Google Maps%'
   OR notes LIKE '%Scraped from%'
   OR notes LIKE '%Updated from%';

-- Clean up notes field (remove Google Maps API references)
UPDATE leads 
SET notes = NULL 
WHERE notes LIKE '%Google Maps API%' 
   OR notes LIKE '%Scraped from%'
   OR notes LIKE '%Updated from%';

-- Verify cleanup
SELECT COUNT(*) as remaining_leads_with_google_maps
FROM leads 
WHERE notes LIKE '%Google Maps%';

-- Should return 0

-- Optional: Move address from notes to address field if needed
-- (Only run if some leads have address in notes but not in address field)
UPDATE leads 
SET address = SUBSTRING(notes FROM 'Address: ([^\n]+)')
WHERE notes LIKE '%Address:%' 
  AND (address IS NULL OR address = '');

-- Show summary
SELECT 
    COUNT(*) as total_leads,
    COUNT(CASE WHEN address IS NOT NULL THEN 1 END) as leads_with_address,
    COUNT(CASE WHEN notes IS NOT NULL AND notes != '' THEN 1 END) as leads_with_notes,
    COUNT(CASE WHEN notes LIKE '%Google Maps%' THEN 1 END) as leads_with_google_maps_in_notes
FROM leads;
