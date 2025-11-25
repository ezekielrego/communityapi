# Deployment Summary

## Files Created for Deployment

1. **`deploy.sh`** - Main deployment script (run this after uploading project)
2. **`passenger_wsgi.py`** - Passenger WSGI configuration file
3. **`.htaccess.template`** - Apache/Passenger configuration template
4. **`DEPLOYMENT_GUIDE.md`** - Detailed deployment instructions
5. **`QUICK_DEPLOY.md`** - Quick reference guide

## Quick Start

### 1. Upload Project
- Zip your project (excluding `venv`, `__pycache__`, `.git`)
- Upload to `/home/techinno/public_html/community/`
- Extract files

### 2. Create `.env` File
```bash
cd /home/techinno/public_html/community
nano .env
```

Add:
```env
SECRET_KEY=your-secret-key-here
DEBUG=False
ALLOWED_HOSTS=community.techinn.online,www.community.techinn.online
```

### 3. Run Deployment
```bash
cd /home/techinno/public_html/community
chmod +x deploy.sh
./deploy.sh
```

## What Gets Configured

✅ Virtual environment activation  
✅ Dependencies installation  
✅ Database migrations  
✅ Static files collection  
✅ Passenger WSGI setup  
✅ Apache .htaccess configuration  
✅ File permissions  
✅ Application restart  

## Project Structure After Deployment

```
/home/techinno/public_html/community/
├── api/                    # Your Django app
├── api project/            # Django project settings
├── manage.py
├── requirements.txt
├── passenger_wsgi.py      # Created by deploy script
├── .htaccess              # Created by deploy script
├── .env                   # Your environment variables
├── staticfiles/           # Collected static files
├── media/                 # User uploaded files
├── tmp/                   # Passenger restart file
│   └── restart.txt
└── deploy.sh              # Deployment script
```

## Verification

After deployment, test:
- Home: `https://community.techinn.online/`
- API: `https://community.techinn.online/api/categories/`
- Admin: `https://community.techinn.online/admin/`

## Common Commands

**Restart app:**
```bash
touch /home/techinno/public_html/community/tmp/restart.txt
```

**View logs:**
```bash
tail -f ~/logs/error_log
```

**Run migrations:**
```bash
source /home/techinno/virtualenv/public_html/community/3.11/bin/activate
cd /home/techinno/public_html/community
python manage.py migrate
```

**Collect static files:**
```bash
python manage.py collectstatic --noinput
```

## Support

If deployment fails:
1. Check error logs: `tail -f ~/logs/error_log`
2. Verify virtual environment path
3. Check file permissions
4. Ensure `.env` file exists with correct values
5. Verify database connection

---

**Ready to deploy! 🚀**

