#!/bin/bash

echo "=========================================="
echo "🔍 CHECKING SERVERS STATUS"
echo "=========================================="

# Check Database
echo ""
echo "📊 Database Connection:"
cd "/home/asiphepamana/Documents/Development/Oyi Lead Generation/Oyi-backend/Oyi-leads-generation"
source venv/bin/activate
python -c "from app.core.database import engine; from sqlalchemy import text; conn = engine.connect(); result = conn.execute(text('SELECT COUNT(*) FROM users')); print(f'  ✅ Connected! Users: {result.scalar()}'); result2 = conn.execute(text('SELECT COUNT(*) FROM packages')); print(f'  ✅ Packages: {result2.scalar()}'); conn.close()" 2>&1

# Check Backend
echo ""
echo "🔧 Backend Server (Port 8000):"
if curl -s http://localhost:8000/docs > /dev/null 2>&1; then
    echo "  ✅ Running at http://localhost:8000"
    echo "  📚 API Docs: http://localhost:8000/docs"
else
    echo "  ❌ Not running"
fi

# Check Frontend
echo ""
echo "⚛️  Frontend Server (Port 3000):"
if curl -s http://localhost:3000 > /dev/null 2>&1; then
    echo "  ✅ Running at http://localhost:3000"
else
    echo "  ❌ Not running or still starting..."
fi

# Check Super Admins
echo ""
echo "👑 Super Admin Users:"
python -c "from app.core.database import SessionLocal; from app.models.user import User, UserRole; db = SessionLocal(); admins = db.query(User).filter(User.role == UserRole.SUPER_ADMIN).all(); [print(f'  ✅ {admin.email}') for admin in admins]; db.close()" 2>&1

echo ""
echo "=========================================="
echo "📋 SUMMARY"
echo "=========================================="
echo "Backend:  http://localhost:8000"
echo "Frontend: http://localhost:3000"
echo "API Docs: http://localhost:8000/docs"
echo "=========================================="
