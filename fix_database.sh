#!/bin/bash
# Fix PostgreSQL database permissions

set -e

echo "🔧 Fixing PostgreSQL database permissions..."

# Drop and recreate database with proper ownership
sudo -u postgres psql <<EOF
DROP DATABASE IF EXISTS oyi_db;
DROP USER IF EXISTS oyi_user;
CREATE USER oyi_user WITH PASSWORD 'oyi_password';
CREATE DATABASE oyi_db OWNER oyi_user;
\c oyi_db
GRANT ALL PRIVILEGES ON DATABASE oyi_db TO oyi_user;
GRANT ALL ON SCHEMA public TO oyi_user;
ALTER SCHEMA public OWNER TO oyi_user;
EOF

echo "✅ Database permissions fixed!"
echo ""
echo "Now run: source venv/bin/activate && alembic upgrade head"
