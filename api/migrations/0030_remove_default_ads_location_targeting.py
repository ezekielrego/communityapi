# Generated migration to remove location targeting from default ads

from django.db import migrations


def remove_location_targeting_from_default_ads(apps, schema_editor):
    """Remove location targeting from default ads so they show to everyone"""
    Advertisement = apps.get_model('api', 'Advertisement')
    
    # Default ad titles
    default_titles = [
        'Premium Services',
        'Special Offer',
        'New Features',
        'Community Hub',
    ]
    
    # Remove all location targeting from default ads
    default_ads = Advertisement.objects.filter(title__in=default_titles)
    for ad in default_ads:
        ad.target_locations.clear()


def reverse_remove_location_targeting(apps, schema_editor):
    """Reverse migration - add Harare location back (optional)"""
    # This is optional - we don't need to reverse this
    pass


class Migration(migrations.Migration):

    dependencies = [
        ('api', '0029_create_default_ads'),
    ]

    operations = [
        migrations.RunPython(remove_location_targeting_from_default_ads, reverse_remove_location_targeting),
    ]

