# Environment Variables Setup Guide

## Quick Setup

1. **Copy the example file:**
   ```bash
   cp env.example .env
   ```

2. **Edit the .env file:**
   ```bash
   nano .env
   ```
   or use your preferred text editor

3. **Update the following REQUIRED variables:**

### Required Variables

```env
# Generate a new secret key:
SECRET_KEY=your-generated-secret-key-here

# Set to False for production
DEBUG=False

# Your domain(s)
ALLOWED_HOSTS=community.techinn.online,www.community.techinn.online
```

### Generate Secret Key

Run this command to generate a secure secret key:
```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Copy the output and paste it as your `SECRET_KEY` value.

### Optional Variables (Update as needed)

- **Email Configuration**: Update email credentials if different
- **Google OAuth**: Update redirect URI for production
- **Firebase**: Add Firebase credentials if using push notifications
- **CORS**: Update allowed origins for production

## File Location

Place the `.env` file in your project root:
```
/home/techinno/public_html/community/.env
```

## Security Notes

⚠️ **IMPORTANT:**
- NEVER commit `.env` to version control
- Keep `.env` file secure and private
- Use strong, unique values for production
- Regenerate `SECRET_KEY` for production
- Set `DEBUG=False` in production

## Verification

After creating `.env`, verify it's being loaded:
```bash
source /home/techinno/virtualenv/public_html/community/3.11/bin/activate
cd /home/techinno/public_html/community
python manage.py check --deploy
```

This will check if your settings are production-ready.

