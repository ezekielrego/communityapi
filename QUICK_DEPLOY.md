# Quick Deployment Guide

## One-Command Deployment

After uploading your project to `/home/techinno/public_html/community/`, simply run:

```bash
cd /home/techinno/public_html/community && chmod +x deploy.sh && ./deploy.sh
```

Or if you prefer the full path:

```bash
source /home/techinno/virtualenv/public_html/community/3.11/bin/activate && cd /home/techinno/public_html/community && chmod +x deploy.sh && ./deploy.sh
```

## What the Script Does

1. ✅ Activates Python 3.11 virtual environment
2. ✅ Installs/updates all dependencies from `requirements.txt`
3. ✅ Runs database migrations
4. ✅ Collects static files
5. ✅ Creates `passenger_wsgi.py` for Passenger
6. ✅ Creates `.htaccess` with proper Passenger configuration
7. ✅ Sets correct file permissions
8. ✅ Restarts the Passenger application

## Before First Deployment

1. **Create `.env` file** (copy from `.env.example` if exists):
   ```bash
   SECRET_KEY=your-generated-secret-key
   DEBUG=False
   ALLOWED_HOSTS=community.techinn.online,www.community.techinn.online
   ```

2. **Generate Secret Key**:
   ```python
   python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
   ```

## After Deployment

- API will be available at: `https://community.techinn.online/api/`
- Admin panel: `https://community.techinn.online/admin/`

## Manual Restart

If you need to restart the app manually:
```bash
touch /home/techinno/public_html/community/tmp/restart.txt
```

## Troubleshooting

**Application not starting?**
- Check logs: `tail -f ~/logs/error_log`
- Verify virtual environment path
- Check file permissions

**Static files not loading?**
- Run: `python manage.py collectstatic --noinput`
- Check `STATIC_ROOT` in settings.py

**Database errors?**
- Run: `python manage.py migrate`
- Verify database credentials

---

**That's it! Your API should be live! 🚀**

