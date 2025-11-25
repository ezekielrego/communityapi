#!/bin/bash

# Script to fix .env file formatting issues

ENV_FILE=".env"

if [ ! -f "$ENV_FILE" ]; then
    echo "Error: .env file not found"
    exit 1
fi

echo "Checking .env file for formatting issues..."

# Create a backup
cp "$ENV_FILE" "${ENV_FILE}.backup"
echo "Backup created: ${ENV_FILE}.backup"

# Fix common issues
# Remove Windows line endings
sed -i 's/\r$//' "$ENV_FILE"

# Remove trailing spaces
sed -i 's/[[:space:]]*$//' "$ENV_FILE"

# Ensure values with special characters are properly quoted
# This is a simple fix - for complex cases, manual editing may be needed
python3 << 'PYTHON_SCRIPT'
import re
import sys

def fix_env_file(filename):
    with open(filename, 'r') as f:
        lines = f.readlines()
    
    fixed_lines = []
    for line in lines:
        line = line.strip()
        if not line or line.startswith('#'):
            fixed_lines.append(line)
            continue
        
        if '=' in line:
            key, value = line.split('=', 1)
            key = key.strip()
            value = value.strip()
            
            # If value contains spaces, @, or special chars and isn't quoted, quote it
            if value and not (value.startswith('"') and value.endswith('"')) and not (value.startswith("'") and value.endswith("'")):
                if ' ' in value or '@' in value or any(c in value for c in ['&', '|', ';', '(', ')', '<', '>']):
                    value = f'"{value}"'
            
            fixed_lines.append(f'{key}={value}')
        else:
            fixed_lines.append(line)
    
    with open(filename, 'w') as f:
        f.write('\n'.join(fixed_lines) + '\n')
    
    print("✓ .env file fixed")

fix_env_file('.env')
PYTHON_SCRIPT

echo "Done! Review the changes and test with: source .env"

