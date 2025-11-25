from django.core.management.base import BaseCommand
from api.models import (
    BlogCategory, BusinessCategory, JobCategory, PropertyCategory,
    AuctionCategory, SportsCategory, PostCategory, EventCategory, ListingCategory
)

class Command(BaseCommand):
    help = 'Populate all category models with initial data'

    def handle(self, *args, **options):
        self.stdout.write("Starting category population...")
        
        # Blog Categories
        blog_cats = [
            {'name': 'Business', 'description': 'Business-related articles', 'icon': 'business-outline', 'color': '#3b82f6'},
            {'name': 'Education', 'description': 'Educational content', 'icon': 'school-outline', 'color': '#10b981'},
            {'name': 'Technology', 'description': 'Tech news and guides', 'icon': 'laptop-outline', 'color': '#8b5cf6'},
            {'name': 'Health & Wellness', 'description': 'Health tips', 'icon': 'medical-outline', 'color': '#ef4444'},
            {'name': 'Lifestyle', 'description': 'Lifestyle tips', 'icon': 'heart-outline', 'color': '#f59e0b'},
            {'name': 'Finance', 'description': 'Financial advice', 'icon': 'card-outline', 'color': '#06b6d4'},
            {'name': 'Travel', 'description': 'Travel guides', 'icon': 'airplane-outline', 'color': '#84cc16'},
            {'name': 'Food & Cooking', 'description': 'Recipes', 'icon': 'restaurant-outline', 'color': '#f97316'},
            {'name': 'Entertainment', 'description': 'Entertainment news', 'icon': 'film-outline', 'color': '#ec4899'},
            {'name': 'Sports', 'description': 'Sports news', 'icon': 'football-outline', 'color': '#22c55e'},
            {'name': 'Politics', 'description': 'Political news', 'icon': 'flag-outline', 'color': '#dc2626'},
        ]
        
        for cat in blog_cats:
            BlogCategory.objects.get_or_create(name=cat['name'], defaults=cat)
        
        # Business Categories
        business_cats = [
            {'name': 'Restaurant & Food', 'description': 'Food services', 'icon': 'restaurant-outline', 'color': '#f59e0b'},
            {'name': 'Retail & Shopping', 'description': 'Retail businesses', 'icon': 'storefront-outline', 'color': '#3b82f6'},
            {'name': 'Health & Medical', 'description': 'Medical services', 'icon': 'medical-outline', 'color': '#ef4444'},
            {'name': 'Beauty & Wellness', 'description': 'Wellness services', 'icon': 'flower-outline', 'color': '#ec4899'},
            {'name': 'Automotive', 'description': 'Car services', 'icon': 'car-outline', 'color': '#64748b'},
            {'name': 'Real Estate', 'description': 'Property sales', 'icon': 'home-outline', 'color': '#8b5cf6'},
            {'name': 'Professional Services', 'description': 'Consulting', 'icon': 'briefcase-outline', 'color': '#10b981'},
            {'name': 'Education & Training', 'description': 'Schools', 'icon': 'school-outline', 'color': '#06b6d4'},
            {'name': 'Technology & IT', 'description': 'IT services', 'icon': 'laptop-outline', 'color': '#84cc16'},
            {'name': 'Entertainment', 'description': 'Entertainment venues', 'icon': 'musical-notes-outline', 'color': '#f97316'},
            {'name': 'Agriculture', 'description': 'Farming services', 'icon': 'leaf-outline', 'color': '#22c55e'},
        ]
        
        for cat in business_cats:
            BusinessCategory.objects.get_or_create(name=cat['name'], defaults=cat)
        
        # Job Categories
        job_cats = [
            {'name': 'Technology', 'description': 'IT and tech roles', 'icon': 'laptop-outline', 'color': '#3b82f6'},
            {'name': 'Healthcare', 'description': 'Medical positions', 'icon': 'medical-outline', 'color': '#ef4444'},
            {'name': 'Education', 'description': 'Teaching roles', 'icon': 'school-outline', 'color': '#10b981'},
            {'name': 'Finance', 'description': 'Financial services', 'icon': 'card-outline', 'color': '#06b6d4'},
            {'name': 'Marketing', 'description': 'Marketing roles', 'icon': 'megaphone-outline', 'color': '#f59e0b'},
            {'name': 'Sales', 'description': 'Sales roles', 'icon': 'trending-up-outline', 'color': '#84cc16'},
            {'name': 'Customer Service', 'description': 'Support roles', 'icon': 'headset-outline', 'color': '#8b5cf6'},
            {'name': 'Administrative', 'description': 'Office admin', 'icon': 'document-outline', 'color': '#64748b'},
            {'name': 'Engineering', 'description': 'Engineering roles', 'icon': 'construct-outline', 'color': '#f97316'},
            {'name': 'Creative', 'description': 'Creative positions', 'icon': 'color-palette-outline', 'color': '#ec4899'},
            {'name': 'Transportation', 'description': 'Transport jobs', 'icon': 'car-outline', 'color': '#22c55e'},
        ]
        
        for cat in job_cats:
            JobCategory.objects.get_or_create(name=cat['name'], defaults=cat)
        
        # Property Categories
        property_cats = [
            {'name': 'Apartment', 'description': 'Apartments for rent', 'icon': 'business-outline', 'color': '#3b82f6'},
            {'name': 'House', 'description': 'Single-family homes', 'icon': 'home-outline', 'color': '#10b981'},
            {'name': 'Townhouse', 'description': 'Townhouses', 'icon': 'home-outline', 'color': '#8b5cf6'},
            {'name': 'Condo', 'description': 'Condominiums', 'icon': 'business-outline', 'color': '#f59e0b'},
            {'name': 'Studio', 'description': 'Studio apartments', 'icon': 'square-outline', 'color': '#06b6d4'},
            {'name': 'Duplex', 'description': 'Duplex homes', 'icon': 'home-outline', 'color': '#84cc16'},
            {'name': 'Commercial', 'description': 'Commercial properties', 'icon': 'business-outline', 'color': '#64748b'},
            {'name': 'Student Housing', 'description': 'Student accommodation', 'icon': 'school-outline', 'color': '#f97316'},
            {'name': 'Shared', 'description': 'Shared spaces', 'icon': 'people-outline', 'color': '#ec4899'},
            {'name': 'Short Term', 'description': 'Short-term rentals', 'icon': 'calendar-outline', 'color': '#22c55e'},
            {'name': 'Luxury', 'description': 'Luxury properties', 'icon': 'diamond-outline', 'color': '#fbbf24'},
        ]
        
        for cat in property_cats:
            PropertyCategory.objects.get_or_create(name=cat['name'], defaults=cat)
        
        # Auction Categories
        auction_cats = [
            {'name': 'Electronics', 'description': 'Electronics and gadgets', 'icon': 'phone-portrait-outline', 'color': '#3b82f6'},
            {'name': 'Furniture', 'description': 'Furniture and decor', 'icon': 'bed-outline', 'color': '#8b5cf6'},
            {'name': 'Art & Collectibles', 'description': 'Artwork and collectibles', 'icon': 'color-palette-outline', 'color': '#ec4899'},
            {'name': 'Jewelry', 'description': 'Jewelry and accessories', 'icon': 'diamond-outline', 'color': '#f59e0b'},
            {'name': 'Vehicles', 'description': 'Cars and vehicles', 'icon': 'car-outline', 'color': '#64748b'},
            {'name': 'Antiques', 'description': 'Antique items', 'icon': 'time-outline', 'color': '#f97316'},
            {'name': 'Real Estate', 'description': 'Property auctions', 'icon': 'home-outline', 'color': '#10b981'},
            {'name': 'Sports Equipment', 'description': 'Sports gear', 'icon': 'football-outline', 'color': '#22c55e'},
            {'name': 'Books & Media', 'description': 'Books and media', 'icon': 'book-outline', 'color': '#06b6d4'},
            {'name': 'Tools & Equipment', 'description': 'Tools and equipment', 'icon': 'construct-outline', 'color': '#84cc16'},
            {'name': 'Musical Instruments', 'description': 'Musical instruments', 'icon': 'musical-notes-outline', 'color': '#a855f7'},
        ]
        
        for cat in auction_cats:
            AuctionCategory.objects.get_or_create(name=cat['name'], defaults=cat)
        
        # Sports Categories
        sports_cats = [
            {'name': 'Football', 'description': 'Football tournaments', 'icon': 'football-outline', 'color': '#22c55e'},
            {'name': 'Basketball', 'description': 'Basketball games', 'icon': 'basketball-outline', 'color': '#f59e0b'},
            {'name': 'Tennis', 'description': 'Tennis matches', 'icon': 'tennisball-outline', 'color': '#10b981'},
            {'name': 'Soccer', 'description': 'Soccer tournaments', 'icon': 'football-outline', 'color': '#3b82f6'},
            {'name': 'Cricket', 'description': 'Cricket matches', 'icon': 'baseball-outline', 'color': '#8b5cf6'},
            {'name': 'Swimming', 'description': 'Swimming competitions', 'icon': 'water-outline', 'color': '#06b6d4'},
            {'name': 'Athletics', 'description': 'Track and field', 'icon': 'fitness-outline', 'color': '#ef4444'},
            {'name': 'Golf', 'description': 'Golf tournaments', 'icon': 'golf-outline', 'color': '#84cc16'},
            {'name': 'Volleyball', 'description': 'Volleyball games', 'icon': 'football-outline', 'color': '#f97316'},
            {'name': 'Badminton', 'description': 'Badminton matches', 'icon': 'tennisball-outline', 'color': '#ec4899'},
            {'name': 'Boxing', 'description': 'Boxing matches', 'icon': 'fitness-outline', 'color': '#dc2626'},
        ]
        
        for cat in sports_cats:
            SportsCategory.objects.get_or_create(name=cat['name'], defaults=cat)
        
        # Post Categories
        post_cats = [
            {'name': 'General', 'description': 'General posts', 'icon': 'chatbubble-outline', 'color': '#3b82f6'},
            {'name': 'Announcement', 'description': 'Important announcements', 'icon': 'megaphone-outline', 'color': '#f59e0b'},
            {'name': 'Question', 'description': 'Questions and help', 'icon': 'help-circle-outline', 'color': '#10b981'},
            {'name': 'Discussion', 'description': 'Community discussions', 'icon': 'people-outline', 'color': '#8b5cf6'},
            {'name': 'News', 'description': 'News and updates', 'icon': 'newspaper-outline', 'color': '#ef4444'},
            {'name': 'Event', 'description': 'Event announcements', 'icon': 'calendar-outline', 'color': '#06b6d4'},
            {'name': 'Sale', 'description': 'Items for sale', 'icon': 'storefront-outline', 'color': '#84cc16'},
            {'name': 'Looking For', 'description': 'Items wanted', 'icon': 'search-outline', 'color': '#f97316'},
            {'name': 'Review', 'description': 'Reviews', 'icon': 'star-outline', 'color': '#ec4899'},
            {'name': 'Tip', 'description': 'Tips and advice', 'icon': 'bulb-outline', 'color': '#22c55e'},
            {'name': 'Emergency', 'description': 'Emergency alerts', 'icon': 'warning-outline', 'color': '#dc2626'},
        ]
        
        for cat in post_cats:
            PostCategory.objects.get_or_create(name=cat['name'], defaults=cat)
        
        # Event Categories
        event_cats = [
            {'name': 'Conference', 'description': 'Business conferences', 'icon': 'business-outline', 'color': '#3b82f6'},
            {'name': 'Workshop', 'description': 'Educational workshops', 'icon': 'school-outline', 'color': '#10b981'},
            {'name': 'Concert', 'description': 'Music concerts', 'icon': 'musical-notes-outline', 'color': '#f59e0b'},
            {'name': 'Festival', 'description': 'Cultural festivals', 'icon': 'flower-outline', 'color': '#ec4899'},
            {'name': 'Sports Event', 'description': 'Sports competitions', 'icon': 'football-outline', 'color': '#22c55e'},
            {'name': 'Networking', 'description': 'Networking events', 'icon': 'people-outline', 'color': '#8b5cf6'},
            {'name': 'Exhibition', 'description': 'Art exhibitions', 'icon': 'color-palette-outline', 'color': '#f97316'},
            {'name': 'Fundraiser', 'description': 'Charity events', 'icon': 'heart-outline', 'color': '#ef4444'},
            {'name': 'Party', 'description': 'Social parties', 'icon': 'wine-outline', 'color': '#84cc16'},
            {'name': 'Tournament', 'description': 'Competitive tournaments', 'icon': 'trophy-outline', 'color': '#06b6d4'},
            {'name': 'Wedding', 'description': 'Wedding ceremonies', 'icon': 'heart-outline', 'color': '#f472b6'},
        ]
        
        for cat in event_cats:
            EventCategory.objects.get_or_create(name=cat['name'], defaults=cat)
        
        # Listing Categories
        listing_cats = [
            {'name': 'For Sale', 'description': 'Items for purchase', 'icon': 'storefront-outline', 'color': '#3b82f6'},
            {'name': 'For Rent', 'description': 'Items for rent', 'icon': 'key-outline', 'color': '#10b981'},
            {'name': 'Services', 'description': 'Services offered', 'icon': 'construct-outline', 'color': '#f59e0b'},
            {'name': 'Jobs', 'description': 'Job opportunities', 'icon': 'briefcase-outline', 'color': '#8b5cf6'},
            {'name': 'Events', 'description': 'Upcoming events', 'icon': 'calendar-outline', 'color': '#06b6d4'},
            {'name': 'Community', 'description': 'Community posts', 'icon': 'people-outline', 'color': '#84cc16'},
            {'name': 'Lost & Found', 'description': 'Lost and found', 'icon': 'search-outline', 'color': '#f97316'},
            {'name': 'Free', 'description': 'Free items', 'icon': 'gift-outline', 'color': '#22c55e'},
            {'name': 'Wanted', 'description': 'Items wanted', 'icon': 'help-circle-outline', 'color': '#ec4899'},
            {'name': 'Trade', 'description': 'Items for trade', 'icon': 'swap-horizontal-outline', 'color': '#64748b'},
            {'name': 'Barter', 'description': 'Barter services', 'icon': 'repeat-outline', 'color': '#a855f7'},
        ]
        
        for cat in listing_cats:
            ListingCategory.objects.get_or_create(name=cat['name'], defaults=cat)
        
        self.stdout.write(self.style.SUCCESS("✅ All categories have been successfully populated!"))
        self.stdout.write("Total: 99 categories created across all models")
