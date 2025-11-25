# Deployment Guide for cPanel/Passenger

This guide will help you deploy the Django API to cPanel using Passenger.

## Prerequisites

1. cPanel access with Python app support
2. Python 3.11 virtual environment created
3. Domain configured: `community.techinn.online`
4. SSH access (recommended) or cPanel File Manager

## Directory Structure

```
/home/techinno/
├── public_html/
│   └── community/          # Your project files go here
│       ├── api/
│       ├── api project/
│       ├── manage.py
│       ├── requirements.txt
│       ├── passenger_wsgi.py
│       ├── .htaccess
│       └── .env
└── virtualenv/
    └── public_html/
        └── community/
            └── 3.11/        # Virtual environment
                └── bin/
                    └── activate
```

## Step-by-Step Deployment

### Step 1: Upload Project Files

1. Zip your project folder (excluding `venv`, `__pycache__`, `*.pyc`, `.git`)
2. Upload the zip file to `/home/techinno/public_html/community/`
3. Extract the zip file in cPanel File Manager or via SSH

### Step 2: Create Virtual Environment (if not exists)

Via SSH:
```bash
cd /home/techinno/virtualenv/public_html/community
python3.11 -m venv 3.11
```

Or via cPanel Python App:
- Create Python app in cPanel
- Select Python 3.11
- Set application root to `/public_html/community`

### Step 3: Set Environment Variables

1. Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```

2. Edit `.env` with your actual values:
   - Generate a new `SECRET_KEY`:
     ```python
     python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
     ```
   - Update `ALLOWED_HOSTS` with your domain
   - Configure email settings
   - Add Firebase credentials (if using push notifications)

### Step 4: Run Deployment Script

Via SSH:
```bash
cd /home/techinno/public_html/community
chmod +x deploy.sh
./deploy.sh
```

Or manually run each step:
```bash
source /home/techinno/virtualenv/public_html/community/3.11/bin/activate
cd /home/techinno/public_html/community
pip install -r requirements.txt
python manage.py migrate
python manage.py collectstatic --noinput
```

### Step 5: Configure Passenger in cPanel

1. Go to cPanel → **Python App**
2. Create new application:
   - **App Directory**: `/public_html/community`
   - **App URL**: `/` (or leave default)
   - **Python Version**: 3.11
   - **Application Root**: `/public_html/community`
   - **Application Startup File**: `passenger_wsgi.py`
   - **Application Entry Point**: `application`

3. Click **Create**

### Step 6: Verify Deployment

1. Visit: `https://community.techinn.online`
2. Test API: `https://community.techinn.online/api/categories/`
3. Check admin: `https://community.techinn.online/admin/`

## Troubleshooting

### Application Not Starting

1. Check Passenger error logs:
   ```bash
   tail -f ~/logs/error_log
   ```

2. Check Python app logs in cPanel → Python App → View Logs

3. Verify virtual environment path in `.htaccess`

4. Restart application:
   ```bash
   touch /home/techinno/public_html/community/tmp/restart.txt
   ```

### Static Files Not Loading

1. Verify `STATIC_ROOT` in settings.py points to `staticfiles/`
2. Run `python manage.py collectstatic` again
3. Check file permissions:
   ```bash
   chmod -R 755 staticfiles/
   ```

### Database Errors

1. Ensure database is created in cPanel
2. Update `DATABASES` in settings.py if using external database
3. Run migrations: `python manage.py migrate`

### Permission Errors

```bash
chmod 755 /home/techinno/public_html/community
chmod 644 /home/techinno/public_html/community/passenger_wsgi.py
chmod 644 /home/techinno/public_html/community/.htaccess
chmod 755 /home/techinno/public_html/community/manage.py
```

### SSL/HTTPS Issues

1. Install SSL certificate in cPanel
2. Uncomment HTTPS redirect in `.htaccess`:
   ```apache
   RewriteEngine On
   RewriteCond %{HTTPS} off
   RewriteRule ^(.*)$ https://%{HTTP_HOST}%{REQUEST_URI} [L,R=301]
   ```

## Updating the Application

1. Upload new files
2. Run deployment script:
   ```bash
   ./deploy.sh
   ```

Or manually:
```bash
source /home/techinno/virtualenv/public_html/community/3.11/bin/activate
cd /home/techinno/public_html/community
pip install -r requirements.txt
python manage.py migrate
python manage.py collectstatic --noinput
touch tmp/restart.txt
```

## Environment Variables

Create a `.env` file in the project root with:

```env
SECRET_KEY=your-secret-key
DEBUG=False
ALLOWED_HOSTS=community.techinn.online,www.community.techinn.online
```

## Security Checklist

- [ ] `DEBUG=False` in production
- [ ] Strong `SECRET_KEY` set
- [ ] `ALLOWED_HOSTS` configured correctly
- [ ] SSL certificate installed
- [ ] HTTPS redirect enabled
- [ ] Database credentials secured
- [ ] Media files permissions set correctly
- [ ] Admin panel secured

## Monitoring

### View Application Logs

```bash
# Error logs
tail -f ~/logs/error_log

# Access logs
tail -f ~/logs/access_log

# Python app logs (in cPanel)
cPanel → Python App → View Logs
```

### Check Application Status

```bash
# Check if Passenger is running
ps aux | grep passenger

# Check Python version
/home/techinno/virtualenv/public_html/community/3.11/bin/python --version
```

## Support

For issues:
1. Check cPanel error logs
2. Check Passenger logs
3. Verify file permissions
4. Ensure virtual environment is activated
5. Verify environment variables are set

---

**Last Updated**: November 2025

