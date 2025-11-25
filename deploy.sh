#!/bin/bash

# ============================================================================
# Django API Deployment Script for cPanel/Passenger
# Domain: community.techinn.online
# ============================================================================

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Configuration
PROJECT_DIR="/home/techinno/public_html/community"
VENV_PATH="/home/techinno/virtualenv/public_html/community/3.11"
DOMAIN="community.techinn.online"
PYTHON_VERSION="3.11"

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}Starting Deployment Process${NC}"
echo -e "${GREEN}========================================${NC}"

# Step 1: Navigate to project directory
echo -e "${YELLOW}[1/8] Navigating to project directory...${NC}"
cd "$PROJECT_DIR" || { echo -e "${RED}Error: Cannot access project directory${NC}"; exit 1; }
echo -e "${GREEN}✓ Current directory: $(pwd)${NC}"

# Step 2: Activate virtual environment
echo -e "${YELLOW}[2/8] Activating virtual environment...${NC}"
if [ ! -f "$VENV_PATH/bin/activate" ]; then
    echo -e "${RED}Error: Virtual environment not found at $VENV_PATH${NC}"
    exit 1
fi
source "$VENV_PATH/bin/activate"
echo -e "${GREEN}✓ Virtual environment activated${NC}"
echo -e "${GREEN}✓ Python version: $(python --version)${NC}"

# Step 3: Upgrade pip and install/update dependencies
echo -e "${YELLOW}[3/8] Installing/updating dependencies...${NC}"
pip install --upgrade pip --quiet
if [ -f "requirements.txt" ]; then
    pip install -r requirements.txt --quiet
    echo -e "${GREEN}✓ Dependencies installed${NC}"
else
    echo -e "${YELLOW}⚠ Warning: requirements.txt not found${NC}"
fi

# Step 4: Set up environment variables (if .env file exists)
echo -e "${YELLOW}[4/8] Setting up environment variables...${NC}"

# Extract only critical variables from .env file using Python (safer)
if [ -f ".env" ]; then
    echo -e "${GREEN}✓ .env file found${NC}"
    # Use Python to extract critical variables safely
    CRITICAL_VARS=$(python3 << 'PYTHON_EOF'
import os
import re

env_file = '.env'
vars_dict = {}
if os.path.exists(env_file):
    with open(env_file, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            match = re.match(r'^([A-Za-z_][A-Za-z0-9_]*)=(.*)$', line)
            if match:
                key = match.group(1)
                value = match.group(2)
                # Remove quotes
                if (value.startswith('"') and value.endswith('"')) or (value.startswith("'") and value.endswith("'")):
                    value = value[1:-1]
                vars_dict[key] = value

# Output only critical variables
for key in ['SECRET_KEY', 'DEBUG', 'ALLOWED_HOSTS']:
    if key in vars_dict:
        print(f'{key}={vars_dict[key]}')
PYTHON_EOF
    )
    
    # Export critical variables
    if [ -n "$CRITICAL_VARS" ]; then
        while IFS='=' read -r key value; do
            export "$key=$value" 2>/dev/null || true
        done <<< "$CRITICAL_VARS"
        echo -e "${GREEN}✓ Critical environment variables loaded${NC}"
    else
        echo -e "${YELLOW}⚠ Could not extract variables from .env. Using defaults.${NC}"
        export DEBUG=False
        export ALLOWED_HOSTS="$DOMAIN,www.$DOMAIN"
        export SECRET_KEY=$(python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())')
    fi
elif [ -f "env.example" ]; then
    echo -e "${YELLOW}⚠ .env file not found. Copying from env.example...${NC}"
    cp env.example .env
    echo -e "${YELLOW}⚠ Please edit .env file with your actual values!${NC}"
    echo -e "${YELLOW}⚠ Using defaults for now. Remember to update .env file!${NC}"
    export DEBUG=False
    export ALLOWED_HOSTS="$DOMAIN,www.$DOMAIN"
    export SECRET_KEY=$(python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())')
else
    echo -e "${YELLOW}⚠ Warning: .env file not found. Using defaults.${NC}"
    echo -e "${YELLOW}⚠ It's recommended to create .env file from env.example${NC}"
    export DEBUG=False
    export ALLOWED_HOSTS="$DOMAIN,www.$DOMAIN"
    export SECRET_KEY=$(python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())')
fi

# Ensure critical variables are set with defaults
export DEBUG="${DEBUG:-False}"
export ALLOWED_HOSTS="${ALLOWED_HOSTS:-$DOMAIN,www.$DOMAIN}"
if [ -z "$SECRET_KEY" ] || [ "$SECRET_KEY" = "django-insecure-CHANGE-THIS-IN-PRODUCTION-USE-RANDOM-KEY" ]; then
    export SECRET_KEY=$(python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())')
    echo -e "${YELLOW}⚠ Generated new SECRET_KEY (update .env file with this value)${NC}"
fi

# Note: Django will read all other variables from .env file via os.environ.get() in settings.py
echo -e "${GREEN}✓ Environment setup complete${NC}"

# Step 5: Run database migrations
echo -e "${YELLOW}[5/8] Running database migrations...${NC}"
python manage.py migrate --noinput
echo -e "${GREEN}✓ Migrations completed${NC}"

# Step 6: Collect static files
echo -e "${YELLOW}[6/8] Collecting static files...${NC}"
python manage.py collectstatic --noinput --clear
echo -e "${GREEN}✓ Static files collected${NC}"

# Step 7: Create passenger_wsgi.py if it doesn't exist
echo -e "${YELLOW}[7/8] Setting up Passenger configuration...${NC}"

# Create passenger_wsgi.py
cat > passenger_wsgi.py << 'EOF'
import sys
import os

# Add the project directory to the Python path
sys.path.insert(0, os.path.dirname(__file__))

# Set the Django settings module
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'api project.settings')

# Import Django WSGI application
from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
EOF

echo -e "${GREEN}✓ passenger_wsgi.py created${NC}"

# Create .htaccess file
cat > .htaccess << EOF
PassengerEnabled On
PassengerAppRoot $PROJECT_DIR
PassengerBaseURI /
PassengerPython $VENV_PATH/bin/python
PassengerAppType wsgi
PassengerStartupFile passenger_wsgi.py

# Security Headers
<IfModule mod_headers.c>
    Header set X-Content-Type-Options "nosniff"
    Header set X-Frame-Options "DENY"
    Header set X-XSS-Protection "1; mode=block"
    Header set Referrer-Policy "strict-origin-when-cross-origin"
</IfModule>

# Enable Compression
<IfModule mod_deflate.c>
    AddOutputFilterByType DEFLATE text/html text/plain text/xml text/css text/javascript application/javascript application/json
</IfModule>

# Cache Static Files
<IfModule mod_expires.c>
    ExpiresActive On
    ExpiresByType image/jpg "access plus 1 year"
    ExpiresByType image/jpeg "access plus 1 year"
    ExpiresByType image/gif "access plus 1 year"
    ExpiresByType image/png "access plus 1 year"
    ExpiresByType text/css "access plus 1 month"
    ExpiresByType application/javascript "access plus 1 month"
</IfModule>

# Prevent access to sensitive files
<FilesMatch "^\.">
    Order allow,deny
    Deny from all
</FilesMatch>

# Redirect to HTTPS (uncomment if SSL is configured)
# RewriteEngine On
# RewriteCond %{HTTPS} off
# RewriteRule ^(.*)$ https://%{HTTP_HOST}%{REQUEST_URI} [L,R=301]
EOF

echo -e "${GREEN}✓ .htaccess created${NC}"

# Step 8: Set proper file permissions
echo -e "${YELLOW}[8/8] Setting file permissions...${NC}"
chmod 755 "$PROJECT_DIR"
chmod 644 passenger_wsgi.py
chmod 644 .htaccess
chmod 755 manage.py

# Set permissions for media and static directories
if [ -d "media" ]; then
    chmod -R 755 media
    echo -e "${GREEN}✓ Media directory permissions set${NC}"
fi

if [ -d "staticfiles" ]; then
    chmod -R 755 staticfiles
    echo -e "${GREEN}✓ Static files directory permissions set${NC}"
fi

# Create tmp directory for Passenger if it doesn't exist
mkdir -p tmp
chmod 755 tmp
touch tmp/restart.txt
chmod 644 tmp/restart.txt
echo -e "${GREEN}✓ Passenger restart file created${NC}"

# Final step: Touch restart.txt to restart Passenger app
echo -e "${YELLOW}Restarting Passenger application...${NC}"
touch tmp/restart.txt
echo -e "${GREEN}✓ Application restart triggered${NC}"

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}Deployment Completed Successfully!${NC}"
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}Your API is now live at: https://$DOMAIN${NC}"
echo -e "${GREEN}API Base URL: https://$DOMAIN/api/${NC}"
echo -e ""
echo -e "${YELLOW}Next Steps:${NC}"
echo -e "1. Verify the site is accessible"
echo -e "2. Check Django admin at: https://$DOMAIN/admin/"
echo -e "3. Test API endpoints"
echo -e "4. Monitor error logs if needed"
echo -e ""
echo -e "${YELLOW}To restart the app manually, run:${NC}"
echo -e "touch $PROJECT_DIR/tmp/restart.txt"

