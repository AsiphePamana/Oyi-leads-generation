#!/usr/bin/env python3
"""
Install packages required for multi-format import functionality
"""
import subprocess
import sys

def install_packages():
    """Install required packages for CSV, Excel, and PDF processing"""
    
    packages = [
        "pandas>=2.0.0",           # Excel and CSV processing
        "openpyxl>=3.1.0",         # Excel file support (.xlsx)
        "xlrd>=2.0.0",             # Excel file support (.xls)
        "PyPDF2>=3.0.0",           # PDF text extraction
        "pdfplumber>=0.9.0",       # Advanced PDF processing
        "python-multipart>=0.0.6", # File upload support
        "chardet>=5.0.0",          # Character encoding detection
    ]
    
    print("📦 Installing packages for multi-format import...")
    
    for package in packages:
        try:
            print(f"Installing {package}...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", package])
            print(f"✅ {package} installed successfully")
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to install {package}: {e}")
            return False
    
    print("\n🎉 All import packages installed successfully!")
    return True

if __name__ == "__main__":
    install_packages()
