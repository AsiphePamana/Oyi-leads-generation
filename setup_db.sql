-- Complete database setup script
DROP DATABASE IF EXISTS oyi_db;
DROP USER IF EXISTS oyi_user;

-- Create user with superuser privileges (for development)
CREATE USER oyi_user WITH PASSWORD 'oyi_password' SUPERUSER CREATEDB;

-- Create database owned by oyi_user
CREATE DATABASE oyi_db WITH OWNER = oyi_user;

-- Connect to the database
\c oyi_db

-- Grant all privileges
GRANT ALL PRIVILEGES ON DATABASE oyi_db TO oyi_user;
GRANT ALL ON SCHEMA public TO oyi_user;
ALTER SCHEMA public OWNER TO oyi_user;
GRANT CREATE ON SCHEMA public TO oyi_user;

-- Show databases
\l

-- Show users
\du
