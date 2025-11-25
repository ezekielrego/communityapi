# Generated migration to create default ads

from django.db import migrations
from django.utils import timezone
from datetime import timedelta


def create_default_ads(apps, schema_editor):
    """Create default advertisements in the database"""
    Advertisement = apps.get_model('api', 'Advertisement')
    User = apps.get_model('api', 'User')
    Location = apps.get_model('api', 'Location')
    
    # Get or create Harare location
    harare_location, _ = Location.objects.get_or_create(
        code='HRE',
        defaults={
            'name': 'Harare',
            'city': 'Harare',
            'country': 'Zimbabwe',
            'is_active': True,
        }
    )
    
    # Get or create a default admin user for ads (or use first superuser)
    admin_user = User.objects.filter(is_superuser=True).first()
    if not admin_user:
        # Create a system user for default ads
        admin_user, _ = User.objects.get_or_create(
            username='system_ads',
            defaults={
                'email': 'ads@system.local',
                'is_staff': True,
                'is_superuser': False,
            }
        )
    
    # Default ads data
    default_ads = [
        {
            'title': 'Premium Services',
            'description': 'Get the best deals on premium services. Limited time offer!',
            'content': 'Discover our premium services and get exclusive deals. Limited time offer for new members!',
            'cta_button_text': 'Learn More',
            'icon': 'star',
            'icon_color': '#3b82f6',
            'position': 'both',
            'link_url': 'https://example.com',
            'phone_number': '',
            'whatsapp_number': '',
            'ad_type': 'banner',
        },
        {
            'title': 'Special Offer',
            'description': 'Exclusive discounts for new members. Join today!',
            'content': 'Join our community today and get exclusive discounts. Special offer for new members only!',
            'cta_button_text': 'Get Started',
            'icon': 'gift',
            'icon_color': '#10b981',
            'position': 'both',
            'link_url': 'https://example.com',
            'phone_number': '',
            'whatsapp_number': '',
            'ad_type': 'banner',
        },
        {
            'title': 'New Features',
            'description': 'Discover amazing new features. Upgrade now!',
            'content': 'Check out our latest features and see what\'s new. Upgrade your experience today!',
            'cta_button_text': 'Explore',
            'icon': 'sparkles',
            'icon_color': '#f59e0b',
            'position': 'both',
            'link_url': 'https://example.com',
            'phone_number': '',
            'whatsapp_number': '',
            'ad_type': 'banner',
        },
        {
            'title': 'Community Hub',
            'description': 'Connect with others in our vibrant community.',
            'content': 'Join our vibrant community and connect with like-minded people. Start networking today!',
            'cta_button_text': 'Join Now',
            'icon': 'people',
            'icon_color': '#8b5cf6',
            'position': 'both',
            'link_url': 'https://example.com',
            'phone_number': '',
            'whatsapp_number': '',
            'ad_type': 'banner',
        },
    ]
    
    # Create default ads if they don't exist
    now = timezone.now()
    for ad_data in default_ads:
        # Check if ad with this title already exists
        if not Advertisement.objects.filter(title=ad_data['title']).exists():
            ad = Advertisement.objects.create(
                advertiser=admin_user,
                **ad_data,
                start_date=now,
                end_date=now + timedelta(days=365),  # Active for 1 year
                budget=1000.00,
                is_active=True,
                unique_users=[],
                unique_users_count=0,
            )
            # Don't add location targeting - these default ads should show to everyone
            # Admin can add location targeting later if needed


def reverse_default_ads(apps, schema_editor):
    """Remove default ads (optional - can be left empty)"""
    Advertisement = apps.get_model('api', 'Advertisement')
    # Remove default ads by title
    default_titles = [
        'Premium Services',
        'Special Offer',
        'New Features',
        'Community Hub',
    ]
    Advertisement.objects.filter(title__in=default_titles).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('api', '0028_advertisement_unique_users_and_more'),
    ]

    operations = [
        migrations.RunPython(create_default_ads, reverse_default_ads),
    ]

