-- Create Package Requests Table
-- Run this SQL script directly in your database

-- Create enum type for request status (if not exists)
DO $$ BEGIN
    CREATE TYPE requeststatus AS ENUM ('pending', 'approved', 'rejected');
EXCEPTION
    WHEN duplicate_object THEN null;
END $$;

-- Create package_requests table
CREATE TABLE IF NOT EXISTS package_requests (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL,
    package_id INTEGER NOT NULL,
    status requeststatus NOT NULL DEFAULT 'pending',
    requested_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    reviewed_at TIMESTAMP WITH TIME ZONE,
    reviewed_by INTEGER,
    
    -- Foreign key constraints
    CONSTRAINT fk_package_requests_user 
        FOREIGN KEY (user_id) 
        REFERENCES users(id) 
        ON DELETE CASCADE,
    
    CONSTRAINT fk_package_requests_package 
        FOREIGN KEY (package_id) 
        REFERENCES packages(id) 
        ON DELETE CASCADE,
    
    CONSTRAINT fk_package_requests_reviewer 
        FOREIGN KEY (reviewed_by) 
        REFERENCES users(id) 
        ON DELETE SET NULL
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS ix_package_requests_id ON package_requests(id);
CREATE INDEX IF NOT EXISTS ix_package_requests_user_id ON package_requests(user_id);
CREATE INDEX IF NOT EXISTS ix_package_requests_package_id ON package_requests(package_id);
CREATE INDEX IF NOT EXISTS ix_package_requests_status ON package_requests(status);
CREATE INDEX IF NOT EXISTS ix_package_requests_user_package_status ON package_requests(user_id, package_id, status);

-- Verify table creation
SELECT 'Package requests table created successfully!' AS status;
SELECT COUNT(*) AS initial_count FROM package_requests;
