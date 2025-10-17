# Fix Installation Issues

## 🔧 Problem: tiktoken and psycopg2-binary Build Failures

### **Issue 1: tiktoken requires Rust compiler**
```
error: can't find Rust compiler
```

### **Issue 2: psycopg2-binary requires PostgreSQL headers**
```
Failed to build psycopg2-binary
```

---

## ✅ Solution: Install System Dependencies

### **Option 1: Install System Dependencies (Recommended)**

```bash
# Install Rust, PostgreSQL dev headers, and build tools
sudo dnf install -y rust cargo postgresql-devel python3-devel gcc gcc-c++ make

# Then install Python packages
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

### **Option 2: Use Custom Installation Script**

```bash
# Run the custom installation script
./install_dependencies.sh
```

This script:
- Installs packages one by one
- Uses `--prefer-binary` for problematic packages
- Provides helpful error messages
- Verifies installation

### **Option 3: Install Rust Manually (if dnf fails)**

```bash
# Install Rust using rustup
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh

# Reload shell
source $HOME/.cargo/env

# Then install Python packages
source venv/bin/activate
pip install -r requirements.txt
```

### **Option 4: Skip Optional Packages**

If you don't need tiktoken (only used for token counting):

```bash
# Install without tiktoken
source venv/bin/activate
pip install -r requirements.txt --no-deps
pip install $(grep -v tiktoken requirements.txt | grep -v "^#" | grep -v "^$")
```

---

## 🚀 Quick Fix Commands

### **All-in-One Fix:**

```bash
# 1. Install system dependencies
sudo dnf install -y rust cargo postgresql-devel python3-devel gcc gcc-c++ make

# 2. Activate venv
source venv/bin/activate

# 3. Upgrade pip
pip install --upgrade pip setuptools wheel

# 4. Install with prefer-binary
pip install --prefer-binary -r requirements.txt

# 5. Verify
python -c "import fastapi, celery, redis, pandas, openai; print('✅ Success!')"
```

---

## 📦 Alternative: Install Problematic Packages Separately

```bash
source venv/bin/activate

# Install everything except problematic packages
pip install fastapi uvicorn sqlalchemy celery redis pandas numpy openai googlemaps

# Try tiktoken with binary preference
pip install --prefer-binary tiktoken

# Try psycopg2-binary with binary preference  
pip install --prefer-binary psycopg2-binary

# If still fails, use psycopg2 (non-binary)
pip install psycopg2
```

---

## 🔍 Verify System Dependencies

### **Check if Rust is installed:**
```bash
rustc --version
cargo --version
```

### **Check if PostgreSQL dev headers are installed:**
```bash
pg_config --version
```

### **Check if build tools are installed:**
```bash
gcc --version
make --version
```

---

## 💡 Understanding the Packages

### **tiktoken:**
- **Purpose:** Token counting for OpenAI API
- **Required:** No (optional optimization)
- **Alternative:** Use OpenAI's API directly without local token counting
- **Requires:** Rust compiler

### **psycopg2-binary:**
- **Purpose:** PostgreSQL database adapter
- **Required:** Yes (for database connection)
- **Alternative:** Use `psycopg2` (requires PostgreSQL dev headers)
- **Requires:** PostgreSQL development headers

---

## 🎯 Recommended Approach

**For Fedora/RHEL systems:**

```bash
# Step 1: Install ALL system dependencies at once
sudo dnf groupinstall "Development Tools"
sudo dnf install -y rust cargo postgresql-devel python3-devel

# Step 2: Clean and recreate venv
rm -rf venv
python3 -m venv venv
source venv/bin/activate

# Step 3: Upgrade pip
pip install --upgrade pip setuptools wheel

# Step 4: Install Python packages
pip install -r requirements.txt

# Step 5: Verify
python << EOF
import fastapi
import celery
import redis
import pandas
import openai
print("✅ All critical packages working!")
EOF
```

---

## 🐛 Troubleshooting

### **If Rust installation fails:**
```bash
# Use rustup instead
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
source $HOME/.cargo/env
```

### **If PostgreSQL headers not found:**
```bash
# Check if PostgreSQL is installed
sudo dnf install postgresql postgresql-devel

# Or use Docker PostgreSQL (no headers needed)
docker run -d -p 5432:5432 -e POSTGRES_PASSWORD=password postgres:15
```

### **If still failing:**
```bash
# Install without problematic packages
pip install -r <(grep -v -E "tiktoken|psycopg2" requirements.txt)

# The platform will work without tiktoken
# Use SQLite instead of PostgreSQL for testing
```

---

## ✅ Success Indicators

After successful installation, you should see:

```bash
$ python -c "import fastapi, celery, redis, pandas, openai; print('✅ OK')"
✅ OK

$ pip list | grep -E "fastapi|celery|redis|pandas|openai"
fastapi          0.104.x
celery           5.3.4
redis            4.5.x
pandas           2.2.3
openai           1.3.x
```

---

## 🚀 Next Steps

Once installation succeeds:

```bash
# Start the platform
./start_all.sh

# Or manually
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

---

**Choose the approach that works best for your system!** 🎉
