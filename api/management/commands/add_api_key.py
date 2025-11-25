from django.core.management.base import BaseCommand
from api.models import ApiClientKey

class Command(BaseCommand):
    help = 'Add the API key to the database'

    def handle(self, *args, **options):
        api_key = 'f0TgIS7Q48KwYBSlyMpOxemxNLOwcaxOdSOPb8huotM'
        
        # Check if API key already exists
        if ApiClientKey.objects.filter(key=api_key).exists():
            self.stdout.write(self.style.WARNING('API key already exists in database'))
        else:
            # Create the API key
            ApiClientKey.objects.create(key=api_key)
            self.stdout.write(self.style.SUCCESS(f'Successfully added API key: {api_key}'))
        
        # Show all API keys
        keys = ApiClientKey.objects.all()
        self.stdout.write(f'\nTotal API keys in database: {keys.count()}')
        for key in keys:
            self.stdout.write(f'  - {key.key[:10]}...')
