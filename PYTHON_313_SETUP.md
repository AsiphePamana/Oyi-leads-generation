# Python 3.13 Setup Guide

## ✅ Fixed Compatibility Issues

The following packages have been updated for Python 3.13 compatibility:

### **Updated Packages:**

1. **pandas**: `2.1.3` → `2.2.3` (Python 3.13 compatible)
2. **numpy**: `1.25.2` → `>=1.26.0` (Python 3.13 compatible)
3. **psycopg2**: `2.9.7` → `psycopg2-binary==2.9.9` (easier installation)
4. **fastapi**: `0.100.0` → `>=0.104.0` (latest stable)
5. **uvicorn**: `0.23.0` → `>=0.24.0` (latest stable)
6. **pydantic**: `1.10.12` → `>=2.0.0` (latest stable)
7. **scrapy**: Temporarily disabled (Python 3.13 compatibility pending)

---

## 🚀 Installation Steps

### **1. Clean Installation (Recommended)**

```bash
# Remove old virtual environment
rm -rf venv

# Create new virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Upgrade pip, setuptools, wheel
pip install --upgrade pip setuptools wheel

# Install dependencies
pip install -r requirements.txt
```

### **2. Verify Installation**

```bash
# Check Python version
python --version
# Should show: Python 3.13.x

# Check pandas version
python -c "import pandas; print(pandas.__version__)"
# Should show: 2.2.3

# Check numpy version
python -c "import numpy; print(numpy.__version__)"
# Should show: 1.26.x or higher

# Check FastAPI
python -c "import fastapi; print(fastapi.__version__)"
# Should show: 0.104.x or higher
```

### **3. Test Import**

```bash
# Test all critical imports
python -c "
import fastapi
import uvicorn
import sqlalchemy
import celery
import redis
import pandas
import numpy
import openai
import googlemaps
print('✅ All imports successful!')
"
```

---

## 🔧 Troubleshooting

### **Issue: pandas installation fails**

```bash
# Install build dependencies
pip install Cython>=0.29.37

# Try installing pandas separately
pip install pandas==2.2.3
```

### **Issue: psycopg2 installation fails**

```bash
# Install PostgreSQL development headers (Fedora)
sudo dnf install postgresql-devel python3-devel

# Or use binary version (already in requirements.txt)
pip install psycopg2-binary==2.9.9
```

### **Issue: playwright installation fails**

```bash
# Install playwright browsers
playwright install
```

### **Issue: Other compilation errors**

```bash
# Install build tools (Fedora)
sudo dnf install gcc gcc-c++ make python3-devel

# Install system dependencies
sudo dnf groupinstall "Development Tools"
```

---

## 📦 Package Versions (Python 3.13 Compatible)

```
fastapi>=0.104.0
uvicorn[standard]>=0.24.0
sqlalchemy==1.4.48
psycopg2-binary==2.9.9
alembic==1.11.1
pydantic>=2.0.0
celery[redis]==5.3.4
redis==5.0.1
pandas==2.2.3
numpy>=1.26.0
openai==1.3.0
googlemaps==4.10.0
```

---

## ✅ What's Working

- ✅ FastAPI backend
- ✅ Celery workers
- ✅ Redis integration
- ✅ PostgreSQL database
- ✅ Pandas data processing
- ✅ NumPy operations
- ✅ OpenAI API
- ✅ Google Places API
- ✅ Email automation
- ✅ WebSocket notifications

---

## ⚠️ Known Limitations

- **Scrapy**: Temporarily disabled due to Python 3.13 compatibility issues
  - Alternative: Use BeautifulSoup, Selenium, or Playwright (all working)
  - Scrapy support expected in future releases

---

## 🎯 Next Steps

After successful installation:

```bash
# 1. Start all services
./start_all.sh

# 2. Check status
./check_status.sh

# 3. Access the platform
# Backend: http://localhost:8000
# API Docs: http://localhost:8000/docs
# Flower: http://localhost:5555
```

---

**✅ Python 3.13 compatibility issues resolved!**
