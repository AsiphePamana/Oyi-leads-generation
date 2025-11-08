-- Fix: Allow NULL values in email column
-- This allows us to save leads with phone only

ALTER TABLE leads ALTER COLUMN email DROP NOT NULL;

-- Verify the change
\d leads
