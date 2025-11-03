#!/usr/bin/env python3
"""
Remove all emojis from Python and shell script files
"""
import os
import re
from pathlib import Path

# Common emojis used in the codebase
EMOJI_PATTERN = re.compile(
    "["
    "\U0001F300-\U0001F9FF"  # Miscellaneous Symbols and Pictographs
    "\U0001F600-\U0001F64F"  # Emoticons
    "\U0001F680-\U0001F6FF"  # Transport and Map Symbols
    "\U00002600-\U000027BF"  # Miscellaneous Symbols
    "\U0001F1E0-\U0001F1FF"  # Flags
    "\U00002702-\U000027B0"
    "\U000024C2-\U0001F251"
    "]+",
    flags=re.UNICODE
)

def remove_emojis_from_file(filepath):
    """Remove emojis from a single file"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Check if file has emojis
        if not EMOJI_PATTERN.search(content):
            return False
        
        # Remove emojis
        cleaned_content = EMOJI_PATTERN.sub('', content)
        
        # Write back
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(cleaned_content)
        
        return True
    except Exception as e:
        print(f"Error processing {filepath}: {e}")
        return False

def main():
    base_path = Path(__file__).parent
    extensions = ['.py', '.sh', '.js', '.ts', '.tsx']
    
    # Exclude directories
    exclude_dirs = {'venv', 'node_modules', '.git', '__pycache__', 'frontend/node_modules'}
    
    files_processed = 0
    files_cleaned = 0
    
    print("=" * 70)
    print("REMOVING EMOJIS FROM CODE FILES")
    print("=" * 70)
    print()
    
    for ext in extensions:
        print(f"Processing {ext} files...")
        
        for filepath in base_path.rglob(f'*{ext}'):
            # Skip excluded directories
            if any(excluded in filepath.parts for excluded in exclude_dirs):
                continue
            
            files_processed += 1
            if remove_emojis_from_file(filepath):
                files_cleaned += 1
                print(f"  Cleaned: {filepath.relative_to(base_path)}")
    
    print()
    print("=" * 70)
    print(f"COMPLETE: Processed {files_processed} files")
    print(f"          Cleaned {files_cleaned} files")
    print("=" * 70)

if __name__ == "__main__":
    main()
