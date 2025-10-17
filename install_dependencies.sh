#!/bin/bash

# Install dependencies with proper handling of problematic packages

echo "🔧 Installing Oyi Platform Dependencies..."
echo "=========================================="

# Activate virtual environment
source venv/bin/activate

# Upgrade pip to latest version
echo "📦 Upgrading pip..."
pip install --upgrade pip setuptools wheel

# Install system dependencies info
echo ""
echo "⚠️  If installation fails, you may need system dependencies:"
echo "   sudo dnf install -y rust cargo postgresql-devel python3-devel gcc gcc-c++ make"
echo ""

# Install packages in order, handling problematic ones separately
echo "📦 Installing core packages..."
pip install fastapi>=0.104.0
pip install "uvicorn[standard]>=0.24.0"
pip install sqlalchemy==1.4.48
pip install alembic==1.11.1
pip install "pydantic>=2.0.0"
pip install "python-jose[cryptography]==3.3.0"
pip install "passlib[bcrypt]==1.7.4"
pip install python-multipart==0.0.6
pip install python-dotenv==1.0.0

echo "📦 Installing Celery and Redis..."
pip install "celery[redis]==5.3.4"
pip install flower==2.0.1

echo "📦 Installing email packages..."
pip install email-validator==2.0.0
pip install jinja2==3.1.2
pip install imapclient==2.3.1
pip install aiosmtplib==2.0.2
pip install emails==0.6.0

echo "📦 Installing AI packages..."
pip install openai>=1.3.0
pip install anthropic>=0.7.0

# Try to install tiktoken with prebuilt wheel
echo "📦 Installing tiktoken (may require Rust)..."
pip install --prefer-binary tiktoken>=0.5.2 || {
    echo "⚠️  tiktoken installation failed. Trying alternative..."
    pip install tiktoken --no-build-isolation || {
        echo "❌ tiktoken installation failed. You may need to install Rust:"
        echo "   curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh"
        echo "   Or: sudo dnf install rust cargo"
    }
}

echo "📦 Installing web scraping packages..."
pip install requests==2.31.0
pip install beautifulsoup4==4.12.2
pip install selenium>=4.15.0
pip install scrapy>=2.11.0 || echo "⚠️  scrapy installation failed (optional)"
pip install playwright>=1.40.0
pip install googlemaps==4.10.0
pip install hunter==2.2.0

echo "📦 Installing data processing packages..."
pip install pandas==2.2.3
pip install "numpy>=1.26.0"
pip install openpyxl==3.1.2
pip install "pypdf>=3.0.0"
pip install pdfplumber==0.9.0

echo "📦 Installing WebSocket packages..."
pip install websockets==12.0
pip install python-socketio==5.10.0

echo "📦 Installing monitoring packages..."
pip install sentry-sdk==1.38.0
pip install prometheus-client==0.19.0

echo "📦 Installing testing packages..."
pip install pytest==7.4.0
pip install pytest-asyncio==0.21.1
pip install pytest-cov==4.1.0
pip install httpx==0.24.1

# Try psycopg2-binary with prebuilt wheel
echo "📦 Installing PostgreSQL adapter..."
pip install --prefer-binary psycopg2-binary==2.9.9 || {
    echo "⚠️  psycopg2-binary installation failed. Trying alternative..."
    pip install psycopg2-binary --no-build-isolation || {
        echo "❌ psycopg2-binary installation failed. You may need:"
        echo "   sudo dnf install postgresql-devel python3-devel gcc"
    }
}

echo ""
echo "=========================================="
echo "✅ Installation Complete!"
echo "=========================================="
echo ""

# Verify critical imports
echo "🧪 Verifying installation..."
python << EOF
import sys
failed = []

packages = [
    'fastapi',
    'uvicorn',
    'sqlalchemy',
    'celery',
    'redis',
    'pandas',
    'numpy',
    'openai',
    'googlemaps'
]

for package in packages:
    try:
        __import__(package)
        print(f"✅ {package}")
    except ImportError as e:
        print(f"❌ {package}: {e}")
        failed.append(package)

# Optional packages
optional = ['tiktoken', 'psycopg2', 'scrapy']
for package in optional:
    try:
        __import__(package)
        print(f"✅ {package} (optional)")
    except ImportError:
        print(f"⚠️  {package} (optional - not installed)")

if failed:
    print(f"\n❌ Failed to import: {', '.join(failed)}")
    sys.exit(1)
else:
    print("\n✅ All critical packages installed successfully!")
EOF

echo ""
echo "🚀 Ready to start the platform!"
echo "   Run: ./start_all.sh"
