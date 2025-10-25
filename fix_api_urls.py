#!/usr/bin/env python3
"""
Fix hardcoded localhost URLs in frontend code
Replace with environment variable usage
"""
import os
import re
from pathlib import Path

# Define the replacement pattern
OLD_PATTERN = r"'http://localhost:8000"
NEW_PATTERN = r"(import.meta.env.VITE_API_URL || 'http://localhost:8000').replace(/\/api\/v1$/, '') + '"

def fix_file(filepath):
    """Fix a single file"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original = content
        
        # Replace single-quoted URLs
        content = content.replace("'http://localhost:8000/api/v1", 
                                  "${import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1'}")
        
        # Replace template literal URLs  
        content = content.replace("`http://localhost:8000/api/v1",
                                  "`${import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1'}")
        
        # Replace double-quoted URLs
        content = content.replace('"http://localhost:8000/api/v1',
                                  '"${import.meta.env.VITE_API_URL || "http://localhost:8000/api/v1"}"')
        
        if content != original:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            return True
        return False
    except Exception as e:
        print(f"Error processing {filepath}: {e}")
        return False

def main():
    """Process all TypeScript files in frontend/src"""
    frontend_src = Path('frontend/src')
    
    if not frontend_src.exists():
        print(f"Error: {frontend_src} does not exist")
        return
    
    changed_files = []
    
    # Find all .ts and .tsx files
    for ext in ['*.ts', '*.tsx']:
        for filepath in frontend_src.rglob(ext):
            if fix_file(filepath):
                changed_files.append(str(filepath))
                print(f"Fixed: {filepath}")
    
    print(f"\nTotal files changed: {len(changed_files)}")
    
    if changed_files:
        print("\nChanged files:")
        for f in changed_files:
            print(f"  - {f}")

if __name__ == '__main__':
    main()
