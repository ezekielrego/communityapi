from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
import uuid
from datetime import timedelta
import secrets
from PIL import Image


class Location(models.Model):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=10, unique=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    address = models.TextField(blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=100, blank=True)
    postal_code = models.CharField(max_length=20, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.code})"


class CommunityStats(models.Model):
    date = models.DateField(unique=True)
    total_users = models.PositiveIntegerField(default=0)
    total_businesses = models.PositiveIntegerField(default=0)
    total_listings = models.PositiveIntegerField(default=0)
    total_events = models.PositiveIntegerField(default=0)
    new_registrations = models.PositiveIntegerField(default=0)
    active_users = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"Community Stats - {self.date}"


class PhoneOTP(models.Model):
    phone = models.CharField(max_length=20, db_index=True)
    otp_code = models.CharField(max_length=6)
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    purpose = models.CharField(max_length=20, default='register')
    attempts = models.PositiveIntegerField(default=0)

    class Meta:
        unique_together = ('phone', 'purpose')

    def is_expired(self):
        """Check if OTP has expired (10 minute lifetime)"""
        expiration_time = self.created_at + timedelta(minutes=10)
        current_time = timezone.now()
        return current_time > expiration_time

    def __str__(self):
        return f"OTP for {self.phone} (Expires at {self.created_at + timedelta(minutes=10)})"


class EmailOTP(models.Model):
    email = models.EmailField(db_index=True)
    otp_code = models.CharField(max_length=6)
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    purpose = models.CharField(max_length=20, default='register')
    attempts = models.PositiveIntegerField(default=0)

    class Meta:
        unique_together = ('email', 'purpose')

    def is_expired(self):
        """Check if OTP has expired (10 minute lifetime)"""
        expiration_time = self.created_at + timedelta(minutes=10)
        current_time = timezone.now()
        return current_time > expiration_time

    def __str__(self):
        return f"OTP for {self.email} (Expires at {self.created_at + timedelta(minutes=10)})"


class User(AbstractUser):
    USER_TYPES = (
        ("registered", "Registered User"),
        ("guest", "Guest User"),
        ("business", "Business Owner"),
        ("admin", "Admin"),
    )

    # Core Fields
    phone = models.CharField(max_length=20, unique=True, blank=True, null=True)
    user_type = models.CharField(max_length=20, choices=USER_TYPES, default="registered")
    is_verified = models.BooleanField(default=False)
    is_phone_verified = models.BooleanField(default=False)
    is_email_verified = models.BooleanField(default=False)
    profile_picture = models.ImageField(upload_to="profiles/", null=True, blank=True)
    bio = models.TextField(blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    gender = models.CharField(max_length=10, choices=[('male', 'Male'), ('female', 'Female'), ('other', 'Other')], blank=True)
    
    # Location and Contact
    location = models.ForeignKey(Location, on_delete=models.SET_NULL, null=True, blank=True)
    address = models.TextField(blank=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    
    # Guest User Fields
    guest_id = models.CharField(max_length=50, unique=True, blank=True, null=True)
    device_id = models.CharField(max_length=100, blank=True, null=True)
    
    # Business Fields
    business_name = models.CharField(max_length=200, blank=True)
    business_type = models.CharField(max_length=100, blank=True)
    business_license = models.CharField(max_length=100, blank=True)
    is_business_verified = models.BooleanField(default=False)
    
    # Agent Fields
    is_agent = models.BooleanField(default=False, help_text="User is an agent")
    is_agent_certified = models.BooleanField(default=False, help_text="Agent is certified by admin")
    agent_discoverable = models.BooleanField(default=True, help_text="Agent can be discovered and suggested to other users")
    agent_license_number = models.CharField(max_length=100, blank=True, help_text="Agent license/certification number")
    agent_application_status = models.CharField(max_length=20, choices=[
        ('not_applied', 'Not Applied'),
        ('pending', 'Pending Approval'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ], default='not_applied')
    
    # Badge Fields
    show_verified_badge = models.BooleanField(default=False, help_text="Show verified badge next to user's name in posts")
    
    # Social and Preferences
    preferences = models.JSONField(default=dict, blank=True)
    social_links = models.JSONField(default=dict, blank=True)
    
    # System Fields
    credit_balance = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    registration_date = models.DateTimeField(auto_now_add=True)
    last_login_ip = models.GenericIPAddressField(null=True, blank=True)
    last_seen = models.DateTimeField(auto_now=True)
    is_active_in_community = models.BooleanField(default=True)
    
    # Firebase Push Notification Token
    fcm_token = models.CharField(max_length=255, blank=True, null=True, help_text="Firebase Cloud Messaging token for push notifications")

    class Meta:
        verbose_name = "User"
        verbose_name_plural = "Users"
        ordering = ["-registration_date"]

    def save(self, *args, **kwargs):
        if not self.guest_id and self.user_type == 'guest':
            self.guest_id = f"guest_{secrets.token_urlsafe(16)}"
        super().save(*args, **kwargs)

    def __str__(self):
        if self.user_type == 'guest':
            return f"Guest User ({self.guest_id})"
        return f"{self.get_full_name()} ({self.email or self.phone}) - {self.user_type.capitalize()}"


class BankAccount(models.Model):
    ACCOUNT_TYPES = (
        ("ecocash", "EcoCash"),
        ("onemoney", "OneMoney"),
        ("rtgs", "RTGS"),
        ("usd", "USD Account"),
        ("zimdollar", "ZWL Account"),
    )

    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="bank_accounts"
    )
    account_type = models.CharField(max_length=20, choices=ACCOUNT_TYPES)
    account_name = models.CharField(max_length=100)
    account_number = models.CharField(max_length=50)
    bank_name = models.CharField(max_length=100, blank=True)
    branch_name = models.CharField(max_length=100, blank=True)
    is_primary = models.BooleanField(default=False)
    verified = models.BooleanField(default=False)
    verification_documents = models.FileField(
        upload_to="bank_verification/", null=True, blank=True
    )

    def __str__(self):
        return f"{self.user.username} - {self.get_account_type_display()} ({self.account_number[-4:]})"


# Community App Models

class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=50, blank=True)
    color = models.CharField(max_length=7, default="#3b82f6")
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Categories"

    def __str__(self):
        return self.name


class Listing(models.Model):
    LISTING_TYPES = (
        ("accommodation", "Accommodation"),
        ("business", "Business"),
        ("vehicle_hire", "Vehicle Hire"),
        ("job", "Job"),
        ("car_sale", "Car Sale"),
        ("house_sale", "House Sale"),
        ("house_rent", "House To Rent"),
        ("auction", "Auction"),
        ("swap", "Swap"),
        ("exchange", "Exchange"),
        ("other", "Other"),
    )

    STATUS_CHOICES = (
        ("active", "Active"),
        ("inactive", "Inactive"),
        ("sold", "Sold"),
        ("rented", "Rented"),
        ("expired", "Expired"),
        ("pending", "Pending Approval"),
    )

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="listings")
    category = models.ForeignKey(Category, on_delete=models.CASCADE, null=True, blank=True)
    business_category = models.ForeignKey('BusinessCategory', on_delete=models.CASCADE, null=True, blank=True)
    listing_type = models.CharField(max_length=20, choices=LISTING_TYPES)
    title = models.CharField(max_length=200)
    description = models.TextField()
    price = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    currency = models.CharField(max_length=3, default="USD")
    
    # Location
    location = models.ForeignKey(Location, on_delete=models.SET_NULL, null=True, blank=True)
    address = models.TextField(default='', blank=True, null=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    
    # Contact
    contact_phone = models.CharField(max_length=20, blank=True)
    contact_email = models.EmailField(blank=True)
    contact_name = models.CharField(max_length=100, blank=True)
    
    # Agent
    agent = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='listing_listings', limit_choices_to={'is_agent_certified': True}, help_text="Certified agent handling this listing")
    
    # Media
    images = models.JSONField(default=list, blank=True)
    videos = models.JSONField(default=list, blank=True)
    featured_image = models.ImageField(upload_to='listings/', null=True, blank=True)
    sub_images = models.JSONField(default=list, blank=True)  # For uploaded sub-images
    # Additional UI fields
    rating = models.DecimalField(max_digits=3, decimal_places=1, null=True, blank=True)
    badge = models.CharField(max_length=20, blank=True)
    # Flexible attributes for type-specific data (features, available, specs, bids, etc.)
    attributes = models.JSONField(default=dict, blank=True)
    
    # House-specific fields
    bedrooms = models.PositiveIntegerField(null=True, blank=True)
    bathrooms = models.PositiveIntegerField(null=True, blank=True)
    area = models.CharField(max_length=50, blank=True)
    furnished = models.BooleanField(default=False)
    parking = models.BooleanField(default=False)
    garden = models.BooleanField(default=False)
    security = models.BooleanField(default=False)
    wifi = models.BooleanField(default=False)
    air_conditioning = models.BooleanField(default=False)
    
    # Status and Features
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="active")
    is_featured = models.BooleanField(default=False)
    is_verified = models.BooleanField(default=False)
    approved = models.BooleanField(default=False, help_text="Admin approval required before listing is visible")
    views_count = models.PositiveIntegerField(default=0)
    likes_count = models.PositiveIntegerField(default=0)
    reviews_count = models.PositiveIntegerField(default=0)
    rated_by = models.JSONField(default=list, blank=True)  # Store user IDs who rated
    
    # Dates
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    expires_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} - {self.get_listing_type_display()}"
    
    def save(self, *args, **kwargs):
        # Check if approved status changed from False to True
        if self.pk:
            try:
                old_instance = Listing.objects.get(pk=self.pk)
                if not old_instance.approved and self.approved:
                    # Listing was just approved - send notification
                    try:
                        from api.models import EnhancedNotification
                        EnhancedNotification.objects.create(
                            recipient=self.user,
                            sender=None,  # System notification
                            notification_type='listing_approved',
                            title='Listing Approved',
                            message=f'Your listing "{self.title}" has been approved and is now visible to other users.',
                            priority='normal',
                            content_type='listing',
                            object_id=str(self.id),
                            action_url=f'/listings/{self.id}',
                        )
                    except Exception as e:
                        print(f"Error creating approval notification: {e}")
            except Listing.DoesNotExist:
                pass
        super().save(*args, **kwargs)


class Event(models.Model):
    EVENT_TYPES = (
        ('sports', 'Sports'),
        ('soccer', 'Soccer'),
        ('pool', 'Pool'),
        ('games', 'Games'),
        ('meeting', 'Meeting'),
        ('social', 'Social'),
        ('educational', 'Educational'),
        ('business', 'Business'),
        ('other', 'Other'),
    )
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organizer = models.ForeignKey(User, on_delete=models.CASCADE, related_name="organized_events")
    title = models.CharField(max_length=200)
    description = models.TextField()
    event_type = models.CharField(max_length=20, choices=EVENT_TYPES)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, null=True, blank=True)
    
    # Date and Time
    event_date = models.DateTimeField()
    end_date = models.DateTimeField(null=True, blank=True)
    is_recurring = models.BooleanField(default=False)
    recurrence_pattern = models.CharField(max_length=50, blank=True)
    
    # Location
    location = models.ForeignKey(Location, on_delete=models.SET_NULL, null=True, blank=True)
    venue_name = models.CharField(max_length=200, blank=True)
    address = models.TextField()
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    
    # Event Details
    max_participants = models.PositiveIntegerField(null=True, blank=True)
    current_participants = models.PositiveIntegerField(default=0)
    entry_fee = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    currency = models.CharField(max_length=3, default="USD")
    
    # Media and Contact
    images = models.JSONField(default=list, blank=True)
    contact_phone = models.CharField(max_length=20, blank=True)
    contact_email = models.EmailField(blank=True)
    
    # Status and Engagement
    STATUS_CHOICES = (
        ("draft", "Draft"),
        ("active", "Active"),
        ("cancelled", "Cancelled"),
        ("completed", "Completed"),
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="active")
    is_published = models.BooleanField(default=False)
    is_featured = models.BooleanField(default=False)
    is_verified = models.BooleanField(default=False)
    is_reported = models.BooleanField(default=False, help_text="Marked as reported by users for admin review")
    views_count = models.PositiveIntegerField(default=0)
    likes_count = models.PositiveIntegerField(default=0)
    attendees_count = models.PositiveIntegerField(default=0)
    cover_image = models.ImageField(upload_to="event_covers/", null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['event_date']

    def __str__(self):
        return f"{self.title} - {self.event_date.strftime('%Y-%m-%d')}"


class EventRegistration(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="registrations")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="event_registrations")
    registration_date = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=[
        ('registered', 'Registered'),
        ('cancelled', 'Cancelled'),
        ('attended', 'Attended'),
        ('no_show', 'No Show'),
    ], default='registered')
    notes = models.TextField(blank=True)

    class Meta:
        unique_together = ('event', 'user')

    def __str__(self):
        return f"{self.user} - {self.event.title}"


class BlogPost(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name="blog_posts")
    category = models.ForeignKey('BlogCategory', on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, max_length=250)
    content = models.TextField()
    excerpt = models.TextField(blank=True)
    featured_image = models.CharField(max_length=500, blank=True, null=True)  # Store image URL
    images = models.JSONField(default=list, blank=True)
    # Display helpers
    read_time = models.CharField(max_length=20, blank=True)
    institution = models.CharField(max_length=200, blank=True)
    
    # SEO and Status
    meta_description = models.CharField(max_length=160, blank=True)
    tags = models.JSONField(default=list, blank=True)
    is_published = models.BooleanField(default=False)
    is_featured = models.BooleanField(default=False)
    
    # Engagement
    views_count = models.PositiveIntegerField(default=0)
    likes_count = models.PositiveIntegerField(default=0)
    comments_count = models.PositiveIntegerField(default=0)
    
    # User interaction tracking
    attributes = models.JSONField(default=dict, blank=True)
    
    # Trending calculation fields
    trending_score = models.FloatField(default=0.0)
    recent_activity_score = models.FloatField(default=0.0)
    last_activity_at = models.DateTimeField(null=True, blank=True)
    is_trending = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    published_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    def calculate_trending_score(self):
        """
        Calculate trending score based on recent activity spikes
        """
        from django.utils import timezone
        from datetime import timedelta
        
        now = timezone.now()
        # Consider activity from last 24 hours
        recent_threshold = now - timedelta(hours=24)
        
        # Base score from total engagement
        base_score = (self.likes_count * 2) + (self.comments_count * 3) + (self.views_count * 0.1)
        
        # Recent activity bonus (higher weight for recent activity)
        recent_bonus = 0
        if self.last_activity_at and self.last_activity_at >= recent_threshold:
            hours_ago = (now - self.last_activity_at).total_seconds() / 3600
            # Higher bonus for more recent activity
            recent_bonus = max(0, 100 - (hours_ago * 5))
        
        # Calculate final trending score
        self.trending_score = base_score + recent_bonus
        self.recent_activity_score = recent_bonus
        
        # Mark as trending if score is above threshold (lowered for posts with no engagement)
        self.is_trending = self.trending_score >= 10.0
        
        return self.trending_score

    def update_activity(self, activity_type='view'):
        """
        Update activity and recalculate trending score
        """
        from django.utils import timezone
        
        now = timezone.now()
        
        if activity_type == 'like':
            self.likes_count += 1
        elif activity_type == 'comment':
            self.comments_count += 1
        elif activity_type == 'view':
            self.views_count += 1
        
        self.last_activity_at = now
        self.calculate_trending_score()
        self.save(update_fields=['likes_count', 'comments_count', 'views_count', 
                                'trending_score', 'recent_activity_score', 
                                'last_activity_at', 'is_trending'])

    @classmethod
    def get_trending_posts(cls, limit=10):
        """
        Get trending blog posts ordered by trending score
        """
        trending_posts = cls.objects.filter(
            is_published=True,
            is_trending=True
        ).order_by('-trending_score', '-created_at')[:limit]
        
        # If no trending posts, return empty queryset
        # The view will handle the fallback to random posts
        return trending_posts

    @classmethod
    def update_all_trending_scores(cls):
        """
        Update trending scores for all published blog posts
        """
        posts = cls.objects.filter(is_published=True)
        for post in posts:
            post.calculate_trending_score()
            post.save(update_fields=['trending_score', 'recent_activity_score', 'is_trending'])


class Comment(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="comments")
    content_type = models.CharField(max_length=20, choices=[
        ('listing', 'Listing'),
        ('event', 'Event'),
        ('blog', 'Blog Post'),
        ('discussion', 'Discussion'),
    ])
    object_id = models.UUIDField()
    content = models.TextField()
    image = models.ImageField(upload_to='comment_images/', null=True, blank=True)
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name="replies")
    likes_count = models.PositiveIntegerField(default=0)
    
    # User interaction tracking
    attributes = models.JSONField(default=dict, blank=True)
    
    is_approved = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user} - {self.content[:50]}..."


class Discussion(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="discussions")
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    content = models.TextField()
    tags = models.JSONField(default=list, blank=True)
    is_pinned = models.BooleanField(default=False)
    is_locked = models.BooleanField(default=False)
    views_count = models.PositiveIntegerField(default=0)
    replies_count = models.PositiveIntegerField(default=0)
    last_activity = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-last_activity']

    def __str__(self):
        return self.title


class Advertisement(models.Model):
    AD_TYPES = (
        ('banner', 'Banner'),
        ('sponsored', 'Sponsored Content'),
        ('popup', 'Popup'),
        ('native', 'Native'),
    )

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    advertiser = models.ForeignKey(User, on_delete=models.CASCADE, related_name="advertisements")
    ad_type = models.CharField(max_length=20, choices=AD_TYPES)
    title = models.CharField(max_length=200)
    content = models.TextField()
    description = models.TextField(blank=True, help_text="Short description for ad cards (used in desktop side ads)")
    image = models.ImageField(upload_to='advertisements/', null=True, blank=True, help_text="Background image for ad")
    video = models.FileField(upload_to='advertisements/videos/', null=True, blank=True, help_text="Video file for ad (small videos only, max 10MB)")
    link_url = models.URLField(blank=True, help_text="Website URL for website action button")
    
    # Desktop Ad Specific Fields
    cta_button_text = models.CharField(max_length=50, default='Learn More', help_text="Call to action button text (e.g., 'Learn More', 'Get Started')")
    icon = models.CharField(max_length=50, default='star', help_text="Ionicons icon name (e.g., 'star', 'gift', 'sparkles')")
    icon_color = models.CharField(max_length=20, default='#3b82f6', help_text="Hex color code for icon (e.g., '#3b82f6')")
    position = models.CharField(max_length=10, choices=[('left', 'Left'), ('right', 'Right'), ('both', 'Both')], default='both', help_text="Desktop ad position")
    
    # Contact Actions
    phone_number = models.CharField(max_length=20, blank=True, help_text="Phone number for call action")
    whatsapp_number = models.CharField(max_length=20, blank=True, help_text="WhatsApp number (without + or country code prefix)")
    
    # Targeting
    target_locations = models.ManyToManyField(Location, blank=True)
    target_categories = models.ManyToManyField(Category, blank=True)
    target_item_types = models.JSONField(default=list, blank=True, help_text="Item types from onboarding (sell, offer, swap, looking_for). Empty list means target all.")
    
    # Campaign
    start_date = models.DateTimeField()
    end_date = models.DateTimeField()
    budget = models.DecimalField(max_digits=10, decimal_places=2)
    spent_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    last_spending_update = models.DateTimeField(null=True, blank=True, help_text="Last time spending was calculated")
    
    # Performance
    impressions = models.PositiveIntegerField(default=0, help_text="Total number of times ad was displayed")
    clicks = models.PositiveIntegerField(default=0, help_text="Total number of clicks on ad")
    unique_users = models.JSONField(default=list, blank=True, help_text="List of user IDs who have seen this ad (for billing)")
    unique_users_count = models.PositiveIntegerField(default=0, help_text="Number of unique users who have seen this ad")
    is_active = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} - {self.advertiser}"


class DeliveryRequest(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('in_progress', 'In Progress'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
    )

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    requester = models.ForeignKey(User, on_delete=models.CASCADE, related_name="delivery_requests")
    deliverer = models.ForeignKey(User, on_delete=models.CASCADE, related_name="delivery_jobs", null=True, blank=True)
    
    # Delivery Details
    pickup_address = models.TextField()
    delivery_address = models.TextField()
    pickup_latitude = models.DecimalField(max_digits=9, decimal_places=6)
    pickup_longitude = models.DecimalField(max_digits=9, decimal_places=6)
    delivery_latitude = models.DecimalField(max_digits=9, decimal_places=6)
    delivery_longitude = models.DecimalField(max_digits=9, decimal_places=6)
    
    # Item Details
    item_description = models.TextField()
    item_value = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    special_instructions = models.TextField(blank=True)
    
    # Pricing
    delivery_fee = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3, default="USD")
    
    # Status and Dates
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    requested_at = models.DateTimeField(auto_now_add=True)
    accepted_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    estimated_delivery = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-requested_at']

    def __str__(self):
        return f"Delivery from {self.pickup_address[:30]}... to {self.delivery_address[:30]}..."


class Donation(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    donor = models.ForeignKey(User, on_delete=models.CASCADE, related_name="donations")
    title = models.CharField(max_length=200)
    description = models.TextField()
    target_amount = models.DecimalField(max_digits=12, decimal_places=2)
    current_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    currency = models.CharField(max_length=3, default="USD")
    
    # Cause and Category
    cause = models.CharField(max_length=100)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    
    # Media
    images = models.JSONField(default=list, blank=True)
    featured_image = models.ImageField(upload_to='donations/', null=True, blank=True)
    
    # Status
    is_active = models.BooleanField(default=True)
    is_verified = models.BooleanField(default=False)
    end_date = models.DateTimeField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} - {self.donor}"


class DonationContribution(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    donation = models.ForeignKey(Donation, on_delete=models.CASCADE, related_name="contributions")
    contributor = models.ForeignKey(User, on_delete=models.CASCADE, related_name="donation_contributions")
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3, default="USD")
    message = models.TextField(blank=True)
    is_anonymous = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.contributor} donated {self.amount} to {self.donation.title}"


# Keep essential models for community app


class Message(models.Model):
    MESSAGE_TYPES = (
        ("system", "System Notification"),
        ("support", "Support Ticket"),
        ("user_msg", "User Message"),
        ("listing_alert", "Listing Alert"),
        ("event_reminder", "Event Reminder"),
        ("delivery_update", "Delivery Update"),
        ("donation_update", "Donation Update"),
    )

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    sender = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="sent_messages"
    )
    receiver = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="received_messages",
        null=True,
        blank=True,
    )
    subject = models.CharField(max_length=200)
    body = models.TextField()
    message_type = models.CharField(max_length=20, choices=MESSAGE_TYPES)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    email_sent = models.BooleanField(default=False)
    sms_sent = models.BooleanField(default=False)
    in_app_delivered = models.BooleanField(default=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.get_message_type_display()}: {self.subject}"


class Notification(models.Model):
    NOTIFICATION_TYPES = (
        ("listing_created", "New Listing Posted"),
        ("event_created", "New Event Created"),
        ("message_received", "New Message Received"),
        ("listing_interest", "Someone Interested in Your Listing"),
        ("event_reminder", "Event Reminder"),
        ("delivery_update", "Delivery Status Update"),
        ("donation_received", "Donation Received"),
        ("comment_received", "New Comment"),
        ("system_alert", "System Alert"),
    )

    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="notifications"
    )
    notification_type = models.CharField(max_length=20, choices=NOTIFICATION_TYPES)
    title = models.CharField(max_length=100)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    action_url = models.URLField(blank=True)
    related_object_type = models.CharField(max_length=20, blank=True)
    related_object_id = models.UUIDField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user.username} - {self.get_notification_type_display()}"


class AuditLog(models.Model):
    ACTION_TYPES = (
        ("create", "Create"),
        ("update", "Update"),
        ("delete", "Delete"),
        ("login", "Login"),
        ("logout", "Logout"),
        ("listing_created", "Listing Created"),
        ("event_created", "Event Created"),
        ("message_sent", "Message Sent"),
        ("donation_made", "Donation Made"),
        ("delivery_requested", "Delivery Requested"),
    )

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    action_type = models.CharField(max_length=20, choices=ACTION_TYPES)
    model_name = models.CharField(max_length=50)
    object_id = models.CharField(max_length=50)
    details = models.JSONField()
    ip_address = models.GenericIPAddressField()
    timestamp = models.DateTimeField(auto_now_add=True)
    user_agent = models.TextField(blank=True)

    class Meta:
        ordering = ["-timestamp"]

    def __str__(self):
        return f"{self.timestamp} - {self.user} {self.action_type} {self.model_name}"


class ApiClientKey(models.Model):
    key = models.CharField(max_length=128, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.key[:6]}…"


class EmailVerification(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="email_verifications")
    token = models.CharField(max_length=128, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    used = models.BooleanField(default=False)

    def is_expired(self):
        return timezone.now() > self.expires_at

    def __str__(self):
        return f"Verification for {self.user.email} (used={self.used})"


class Agent(models.Model):
    """Agent model for vehicle management"""
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.name} ({self.email})"


class Vehicle(models.Model):
    make = models.CharField(max_length=100)
    type = models.CharField(max_length=100)
    owner_name = models.CharField(max_length=100)
    surname = models.CharField(max_length=100, default='')  # ✅ newly added
    license_plate = models.CharField(max_length=50, default='')  # ✅ newly added
    owner_id_image = models.ImageField(upload_to='ids/', null=True, blank=True)
    license_image = models.ImageField(upload_to='licenses/', null=True, blank=True)
    car_picture = models.ImageField(upload_to='vehicles/', null=True, blank=True)
    profile_picture = models.ImageField(upload_to='vehicle_profiles/', null=True, blank=True)
    address = models.TextField(null=True, blank=True)
    route_from = models.CharField(max_length=100, null=True, blank=True)
    route_to = models.CharField(max_length=100, null=True, blank=True)
    reliability_scale = models.IntegerField()
    verified = models.IntegerField(default=0, blank=True, null=True)
    econetline = models.CharField(max_length=15)
    netoneline = models.CharField(max_length=15)
    other_dt = models.TextField(null=True, blank=True)
    last_updated = models.DateField(default=timezone.now) 
    password = models.CharField(max_length=100, null=True, blank=True)
    agent = models.ForeignKey(Agent, on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return f"{self.make} ({self.owner_name} {self.surname})"

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if self.owner_id_image:
            self.resize_image(self.owner_id_image.path)
        if self.license_image:
            self.resize_image(self.license_image.path)
        if self.car_picture:
            self.resize_image(self.car_picture.path)
        if self.profile_picture:
            self.resize_image(self.profile_picture.path)
        
    def resize_image(self, path):
        img = Image.open(path)
        max_size = (500, 300)
        img.thumbnail(max_size)
        img.save(path, quality=85)


class VehicleCategory(models.Model):
    make = models.CharField(max_length=100)
    model = models.CharField(max_length=100)
    capacity_seats = models.IntegerField()
    max_kg_gross_mass = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.make} {self.model}"


class BlogCategory(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=50, default='document-text-outline')
    color = models.CharField(max_length=7, default="#3b82f6")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Blog Categories"

    def __str__(self):
        return self.name


class BusinessCategory(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=50, default='business-outline')
    color = models.CharField(max_length=7, default="#10b981")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Business Categories"

    def __str__(self):
        return self.name


class JobCategory(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=50, default='briefcase-outline')
    color = models.CharField(max_length=7, default="#f59e0b")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Job Categories"

    def __str__(self):
        return self.name


class PropertyCategory(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=50, default='home-outline')
    color = models.CharField(max_length=7, default="#8b5cf6")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Property Categories"

    def __str__(self):
        return self.name


class AuctionCategory(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=50, default='gavel-outline')
    color = models.CharField(max_length=7, default="#ef4444")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Auction Categories"

    def __str__(self):
        return self.name


class SportsCategory(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=50, default='football-outline')
    color = models.CharField(max_length=7, default="#06b6d4")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Sports Categories"

    def __str__(self):
        return self.name


class PostCategory(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=50, default='chatbubble-outline')
    color = models.CharField(max_length=7, default="#84cc16")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Post Categories"

    def __str__(self):
        return self.name


class EventCategory(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=50, default='calendar-outline')
    color = models.CharField(max_length=7, default="#f97316")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Event Categories"

    def __str__(self):
        return self.name


class ListingCategory(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=50, default='list-outline')
    color = models.CharField(max_length=7, default="#6366f1")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Listing Categories"

    def __str__(self):
        return self.name


# Enhanced Notification System

class UserInteraction(models.Model):
    """Track all user interactions (likes, follows, comments, etc.)"""
    INTERACTION_TYPES = (
        ('like', 'Like'),
        ('follow', 'Follow'),
        ('comment', 'Comment'),
        ('reply', 'Reply'),
        ('share', 'Share'),
        ('view', 'View'),
        ('bookmark', 'Bookmark'),
        ('report', 'Report'),
        ('register_event', 'Event Registration'),
        ('donation', 'Donation'),
        ('delivery_request', 'Delivery Request'),
    )
    
    CONTENT_TYPES = (
        ('listing', 'Listing'),
        ('event', 'Event'),
        ('blog', 'Blog Post'),
        ('discussion', 'Discussion'),
        ('user', 'User Profile'),
        ('donation', 'Donation'),
        ('delivery', 'Delivery Request'),
    )
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="interactions")
    interaction_type = models.CharField(max_length=20, choices=INTERACTION_TYPES)
    content_type = models.CharField(max_length=20, choices=CONTENT_TYPES)
    object_id = models.UUIDField()
    
    # Additional context
    metadata = models.JSONField(default=dict, blank=True)  # Store additional data like comment text, etc.
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('user', 'interaction_type', 'content_type', 'object_id')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['content_type', 'object_id']),
            models.Index(fields=['user', 'interaction_type']),
        ]

    def __str__(self):
        return f"{self.user.username} {self.get_interaction_type_display()} {self.get_content_type_display()}"


class NotificationPreference(models.Model):
    """User notification preferences"""
    NOTIFICATION_CHANNELS = (
        ('push', 'Push Notification'),
        ('email', 'Email'),
        ('sms', 'SMS'),
        ('in_app', 'In-App'),
    )
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="notification_preferences")
    notification_type = models.CharField(max_length=50)  # e.g., 'like', 'comment', 'follow'
    channel = models.CharField(max_length=10, choices=NOTIFICATION_CHANNELS)
    is_enabled = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ('user', 'notification_type', 'channel')

    def __str__(self):
        return f"{self.user.username} - {self.notification_type} via {self.channel}"


class EnhancedNotification(models.Model):
    """Enhanced notification system for all types of interactions"""
    NOTIFICATION_TYPES = (
        # Social Interactions
        ('like', 'Someone liked your content'),
        ('follow', 'Someone followed you'),
        ('comment', 'New comment on your content'),
        ('reply', 'Reply to your comment'),
        ('share', 'Someone shared your content'),
        
        # Content Interactions
        ('listing_interest', 'Interest in your listing'),
        ('event_registration', 'New event registration'),
        ('event_reminder', 'Event reminder'),
        ('blog_published', 'Your blog was published'),
        ('discussion_reply', 'Reply to your discussion'),
        
        # System Notifications
        ('verification', 'Account verification'),
        ('payment', 'Payment notification'),
        ('delivery_update', 'Delivery status update'),
        ('donation_received', 'Donation received'),
        ('donation_goal', 'Donation goal reached'),
        
        # Admin/Moderation
        ('content_approved', 'Content approved'),
        ('content_rejected', 'Content rejected'),
        ('warning', 'Account warning'),
        ('suspension', 'Account suspended'),
        
        # Agent Notifications
        ('agent_assigned', 'Assigned to handle listing'),
        ('job_approved', 'Job posting approved'),
        
        # Marketing/Promotional
        ('promotion', 'Promotional offer'),
        ('featured', 'Content featured'),
        ('achievement', 'Achievement unlocked'),
    )
    
    PRIORITY_LEVELS = (
        ('low', 'Low'),
        ('normal', 'Normal'),
        ('high', 'High'),
        ('urgent', 'Urgent'),
    )
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    recipient = models.ForeignKey(User, on_delete=models.CASCADE, related_name="enhanced_notifications")
    sender = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="sent_notifications")
    
    # Notification content
    notification_type = models.CharField(max_length=30, choices=NOTIFICATION_TYPES)
    title = models.CharField(max_length=200)
    message = models.TextField()
    priority = models.CharField(max_length=10, choices=PRIORITY_LEVELS, default='normal')
    
    # Related content
    content_type = models.CharField(max_length=20, blank=True)  # listing, event, blog, etc.
    object_id = models.UUIDField(null=True, blank=True)
    action_url = models.URLField(blank=True)
    
    # Additional data
    metadata = models.JSONField(default=dict, blank=True)  # Store additional context
    
    # Delivery status
    is_read = models.BooleanField(default=False)
    read_at = models.DateTimeField(null=True, blank=True)
    
    # Channel delivery status
    push_sent = models.BooleanField(default=False)
    email_sent = models.BooleanField(default=False)
    sms_sent = models.BooleanField(default=False)
    in_app_delivered = models.BooleanField(default=True)
    
    # Firebase integration
    firebase_message_id = models.CharField(max_length=200, blank=True)
    firebase_topic = models.CharField(max_length=100, blank=True)
    
    # Timing
    scheduled_at = models.DateTimeField(null=True, blank=True)  # For scheduled notifications
    expires_at = models.DateTimeField(null=True, blank=True)  # For expiring notifications
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['recipient', 'is_read']),
            models.Index(fields=['notification_type']),
            models.Index(fields=['content_type', 'object_id']),
            models.Index(fields=['scheduled_at']),
        ]

    def __str__(self):
        return f"{self.recipient.username} - {self.get_notification_type_display()}"

    def mark_as_read(self):
        """Mark notification as read"""
        if not self.is_read:
            self.is_read = True
            self.read_at = timezone.now()
            self.save(update_fields=['is_read', 'read_at'])


class NotificationTemplate(models.Model):
    """Templates for different notification types"""
    NOTIFICATION_TYPES = (
        ('like', 'Like Notification'),
        ('follow', 'Follow Notification'),
        ('comment', 'Comment Notification'),
        ('reply', 'Reply Notification'),
        ('event_reminder', 'Event Reminder'),
        ('listing_interest', 'Listing Interest'),
        ('system', 'System Notification'),
    )
    
    CHANNELS = (
        ('push', 'Push Notification'),
        ('email', 'Email'),
        ('sms', 'SMS'),
        ('in_app', 'In-App'),
    )
    
    notification_type = models.CharField(max_length=30, choices=NOTIFICATION_TYPES)
    channel = models.CharField(max_length=10, choices=CHANNELS)
    title_template = models.CharField(max_length=200)
    message_template = models.TextField()
    
    # Template variables (e.g., {user_name}, {content_title}, {action})
    variables = models.JSONField(default=list, blank=True)
    
    # Settings
    is_active = models.BooleanField(default=True)
    priority = models.CharField(max_length=10, choices=EnhancedNotification.PRIORITY_LEVELS, default='normal')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ('notification_type', 'channel')

    def __str__(self):
        return f"{self.get_notification_type_display()} - {self.get_channel_display()}"


class NotificationBatch(models.Model):
    """For batch notifications (e.g., daily digest, weekly summary)"""
    BATCH_TYPES = (
        ('daily_digest', 'Daily Digest'),
        ('weekly_summary', 'Weekly Summary'),
        ('monthly_report', 'Monthly Report'),
        ('event_reminders', 'Event Reminders'),
        ('listing_expiry', 'Listing Expiry Alerts'),
    )
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    batch_type = models.CharField(max_length=30, choices=BATCH_TYPES)
    title = models.CharField(max_length=200)
    message = models.TextField()
    
    # Batch settings
    scheduled_at = models.DateTimeField()
    is_sent = models.BooleanField(default=False)
    sent_at = models.DateTimeField(null=True, blank=True)
    
    # Target users
    target_users = models.ManyToManyField(User, blank=True)
    target_criteria = models.JSONField(default=dict, blank=True)  # Filter criteria
    
    # Results
    total_sent = models.PositiveIntegerField(default=0)
    total_failed = models.PositiveIntegerField(default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-scheduled_at']

    def __str__(self):
        return f"{self.get_batch_type_display()} - {self.scheduled_at}"


class NotificationAnalytics(models.Model):
    """Analytics for notification performance"""
    date = models.DateField()
    notification_type = models.CharField(max_length=30)
    channel = models.CharField(max_length=10)
    
    # Counts
    total_sent = models.PositiveIntegerField(default=0)
    total_delivered = models.PositiveIntegerField(default=0)
    total_opened = models.PositiveIntegerField(default=0)
    total_clicked = models.PositiveIntegerField(default=0)
    
    # Rates
    delivery_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    open_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    click_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('date', 'notification_type', 'channel')
        ordering = ['-date']

    def __str__(self):
        return f"{self.date} - {self.notification_type} ({self.channel})"


# =============================================================================
# AGENT AND PAYMENT MODELS
# =============================================================================

class PaymentConfig(models.Model):
    """Configuration for payment URLs and amounts for different services"""
    SERVICE_TYPES = (
        ('agent_application', 'Agent Application'),
        ('business_verification', 'Business Verification'),
        ('listing_featured', 'Featured Listing'),
        ('premium_membership', 'Premium Membership'),
        ('contact_verification', 'Contact Verification'),
        ('ad_placement', 'Advertisement Placement'),
    )
    
    service_type = models.CharField(max_length=50, choices=SERVICE_TYPES, unique=True)
    payment_url = models.URLField(help_text="Payment gateway URL for this service")
    amount = models.DecimalField(max_digits=10, decimal_places=2, help_text="Payment amount")
    currency = models.CharField(max_length=3, default="USD")
    is_active = models.BooleanField(default=True)
    description = models.TextField(blank=True, help_text="Description of what this payment is for")
    # For ad_placement: daily price per day for ads
    daily_price_per_day = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, help_text="Daily price per day (for ad placement, default $3)")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['service_type']
        verbose_name = "Payment Configuration"
        verbose_name_plural = "Payment Configurations"
    
    def __str__(self):
        return f"{self.get_service_type_display()} - {self.currency} {self.amount}"


class AgentApplication(models.Model):
    """Track agent applications and payments"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='agent_applications')
    service_type = models.CharField(max_length=50, default='agent_application')
    status = models.CharField(max_length=20, choices=[
        ('pending_payment', 'Pending Payment'),
        ('payment_completed', 'Payment Completed'),
        ('under_review', 'Under Review'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ], default='pending_payment')
    
    payment_config = models.ForeignKey(PaymentConfig, on_delete=models.SET_NULL, null=True, blank=True)
    payment_reference = models.CharField(max_length=200, blank=True, help_text="Payment transaction reference")
    payment_amount = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    payment_currency = models.CharField(max_length=3, default="USD")
    
    application_date = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)
    reviewed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='reviewed_agent_applications')
    rejection_reason = models.TextField(blank=True)
    
    notes = models.TextField(blank=True, help_text="Admin notes")
    
    class Meta:
        ordering = ['-application_date']
        verbose_name = "Agent Application"
        verbose_name_plural = "Agent Applications"
    
    def __str__(self):
        return f"{self.user.username} - {self.get_status_display()}"


# =============================================================================
# SEPARATE MODELS FOR DIFFERENT LISTING TYPES
# =============================================================================

class HouseRental(models.Model):
    """Separate model for house rental listings"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="house_rentals")
    title = models.CharField(max_length=200)
    description = models.TextField()
    price = models.DecimalField(max_digits=12, decimal_places=2)
    currency = models.CharField(max_length=3, default="USD")
    
    # Location
    address = models.CharField(max_length=300)
    location = models.CharField(max_length=200, blank=True)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    
    # Contact
    contact_phone = models.CharField(max_length=20, blank=True)
    contact_email = models.EmailField(blank=True)
    contact_name = models.CharField(max_length=100, blank=True)
    
    # Agent
    agent = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='house_rental_listings', limit_choices_to={'is_agent_certified': True}, help_text="Certified agent handling this listing")
    
    # Media
    featured_image = models.ImageField(upload_to='house_rentals/', null=True, blank=True)
    images = models.JSONField(default=list, blank=True)
    
    # House-specific fields
    bedrooms = models.PositiveIntegerField()
    bathrooms = models.PositiveIntegerField()
    area = models.CharField(max_length=50, blank=True)
    furnished = models.BooleanField(default=False)
    parking = models.BooleanField(default=False)
    garden = models.BooleanField(default=False)
    security = models.BooleanField(default=False)
    wifi = models.BooleanField(default=False)
    air_conditioning = models.BooleanField(default=False)
    water = models.BooleanField(default=False)
    electricity = models.BooleanField(default=False)
    durawall = models.BooleanField(default=False)
    ceiling = models.BooleanField(default=False)
    painted = models.BooleanField(default=False)
    tiled = models.BooleanField(default=False)
    
    # Status
    status = models.CharField(max_length=20, choices=[
        ('available', 'Available'),
        ('rented', 'Rented'),
        ('pending', 'Pending'),
    ], default="available")
    approved = models.BooleanField(default=False, help_text="Admin approval required before listing is visible")
    
    # Engagement
    views_count = models.PositiveIntegerField(default=0)
    likes_count = models.PositiveIntegerField(default=0)
    rating = models.DecimalField(max_digits=3, decimal_places=1, null=True, blank=True)
    reviews_count = models.PositiveIntegerField(default=0)
    rated_by = models.JSONField(default=list, blank=True)
    liked_by = models.JSONField(default=list, blank=True)
    
    # Dates
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    expires_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} - {self.user.username}"
    
    def save(self, *args, **kwargs):
        # Check if approved status changed from False to True
        was_approved = False
        if self.pk:
            try:
                old_instance = HouseRental.objects.get(pk=self.pk)
                was_approved = not old_instance.approved and self.approved
            except HouseRental.DoesNotExist:
                pass
        
        super().save(*args, **kwargs)
        
        # Create notification after save to avoid transaction issues
        if was_approved:
            try:
                from django.db import transaction
                from api.models import EnhancedNotification
                
                def create_notification():
                    # object_id can be None or string for non-UUID models
                    EnhancedNotification.objects.create(
                        recipient=self.user,
                        sender=None,  # System notification
                        notification_type='listing_approved',
                        title='House Rental Approved',
                        message=f'Your house rental listing "{self.title}" has been approved and is now visible to other users.',
                        priority='normal',
                        content_type='house_rental',
                        object_id=None,  # HouseRental uses integer ID, not UUID
                        action_url=f'/house-rentals/{self.id}',
                    )
                
                # Use on_commit to ensure notification is created after transaction commits
                transaction.on_commit(create_notification)
            except Exception as e:
                print(f"Error creating approval notification: {e}")


class Auction(models.Model):
    """Separate model for auction listings"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="auctions")
    title = models.CharField(max_length=200)
    description = models.TextField()
    starting_price = models.DecimalField(max_digits=12, decimal_places=2)
    current_bid = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    currency = models.CharField(max_length=3, default="USD")
    
    # Location
    address = models.CharField(max_length=300, blank=True)
    location = models.CharField(max_length=200, blank=True)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    
    # Contact
    contact_phone = models.CharField(max_length=20, blank=True)
    contact_email = models.EmailField(blank=True)
    contact_name = models.CharField(max_length=100, blank=True)
    
    # Agent
    agent = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='auction_listings', limit_choices_to={'is_agent_certified': True}, help_text="Certified agent handling this listing")
    
    # Media
    featured_image = models.ImageField(upload_to='auctions/', null=True, blank=True)
    images = models.JSONField(default=list, blank=True)
    
    # Auction-specific fields
    category = models.ForeignKey(AuctionCategory, on_delete=models.CASCADE, null=True, blank=True)
    condition = models.CharField(max_length=50, choices=[
        ('new', 'New'),
        ('like_new', 'Like New'),
        ('good', 'Good'),
        ('fair', 'Fair'),
        ('poor', 'Poor'),
    ], default="good")
    
    # Status
    status = models.CharField(max_length=20, choices=[
        ('active', 'Active'),
        ('ended', 'Ended'),
        ('cancelled', 'Cancelled'),
    ], default="active")
    approved = models.BooleanField(default=False, help_text="Admin approval required before listing is visible")
    
    # Timing
    start_time = models.DateTimeField(auto_now_add=True)
    end_time = models.DateTimeField()
    
    # Engagement
    views_count = models.PositiveIntegerField(default=0)
    likes_count = models.PositiveIntegerField(default=0)
    bids_count = models.PositiveIntegerField(default=0)
    
    # Dates
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} - {self.user.username}"
    
    def save(self, *args, **kwargs):
        # Check if approved status changed from False to True
        was_approved = False
        if self.pk:
            try:
                old_instance = Auction.objects.get(pk=self.pk)
                was_approved = not old_instance.approved and self.approved
            except Auction.DoesNotExist:
                pass
        
        super().save(*args, **kwargs)
        
        # Create notification after save to avoid transaction issues
        if was_approved:
            try:
                from django.db import transaction
                from api.models import EnhancedNotification
                
                def create_notification():
                    # object_id can be None or string for non-UUID models
                    EnhancedNotification.objects.create(
                        recipient=self.user,
                        sender=None,  # System notification
                        notification_type='listing_approved',
                        title='Auction Approved',
                        message=f'Your auction listing "{self.title}" has been approved and is now visible to other users.',
                        priority='normal',
                        content_type='auction',
                        object_id=None,  # Auction uses integer ID, not UUID
                        action_url=f'/auctions/{self.id}',
                    )
                
                # Use on_commit to ensure notification is created after transaction commits
                transaction.on_commit(create_notification)
            except Exception as e:
                print(f"Error creating approval notification: {e}")


class VehicleHire(models.Model):
    """Separate model for vehicle hire listings"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="vehicle_hires")
    title = models.CharField(max_length=200)
    description = models.TextField()
    price_per_day = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3, default="USD")
    
    # Location
    address = models.CharField(max_length=300, blank=True)
    location = models.CharField(max_length=200, blank=True)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    
    # Contact
    contact_phone = models.CharField(max_length=20, blank=True)
    contact_email = models.EmailField(blank=True)
    contact_name = models.CharField(max_length=100, blank=True)
    
    # Agent
    agent = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='vehicle_hire_listings', limit_choices_to={'is_agent_certified': True}, help_text="Certified agent handling this listing")
    
    # Media
    featured_image = models.ImageField(upload_to='vehicle_hires/', null=True, blank=True)
    images = models.JSONField(default=list, blank=True)
    
    # Vehicle-specific fields
    make = models.CharField(max_length=100)
    model = models.CharField(max_length=100)
    year = models.PositiveIntegerField()
    vehicle_type = models.CharField(max_length=50, choices=[
        ('car', 'Car'),
        ('truck', 'Truck'),
        ('motorcycle', 'Motorcycle'),
        ('bus', 'Bus'),
        ('van', 'Van'),
    ], default="car")
    fuel_type = models.CharField(max_length=20, choices=[
        ('petrol', 'Petrol'),
        ('diesel', 'Diesel'),
        ('electric', 'Electric'),
        ('hybrid', 'Hybrid'),
    ], default="petrol")
    transmission = models.CharField(max_length=20, choices=[
        ('manual', 'Manual'),
        ('automatic', 'Automatic'),
    ], default="manual")
    seats = models.PositiveIntegerField(default=4)
    
    # Status
    status = models.CharField(max_length=20, choices=[
        ('available', 'Available'),
        ('hired', 'Hired'),
        ('maintenance', 'Under Maintenance'),
    ], default="available")
    approved = models.BooleanField(default=False, help_text="Admin approval required before listing is visible")
    
    # Engagement
    views_count = models.PositiveIntegerField(default=0)
    likes_count = models.PositiveIntegerField(default=0)
    rating = models.DecimalField(max_digits=3, decimal_places=1, null=True, blank=True)
    reviews_count = models.PositiveIntegerField(default=0)
    rated_by = models.JSONField(default=list, blank=True)
    
    # Dates
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.make} {self.model} - {self.user.username}"
    
    def save(self, *args, **kwargs):
        # Check if approved status changed from False to True
        was_approved = False
        if self.pk:
            try:
                old_instance = VehicleHire.objects.get(pk=self.pk)
                was_approved = not old_instance.approved and self.approved
            except VehicleHire.DoesNotExist:
                pass
        
        super().save(*args, **kwargs)
        
        # Create notification after save to avoid transaction issues
        if was_approved:
            try:
                from django.db import transaction
                from api.models import EnhancedNotification
                
                def create_notification():
                    # object_id can be None or string for non-UUID models
                    EnhancedNotification.objects.create(
                        recipient=self.user,
                        sender=None,  # System notification
                        notification_type='listing_approved',
                        title='Vehicle Hire Approved',
                        message=f'Your vehicle hire listing "{self.title}" has been approved and is now visible to other users.',
                        priority='normal',
                        content_type='vehicle_hire',
                        object_id=None,  # VehicleHire uses integer ID, not UUID
                        action_url=f'/vehicle-hires/{self.id}',
                    )
                
                # Use on_commit to ensure notification is created after transaction commits
                transaction.on_commit(create_notification)
            except Exception as e:
                print(f"Error creating approval notification: {e}")


class Job(models.Model):
    """Separate model for job listings"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="jobs")
    title = models.CharField(max_length=200)
    description = models.TextField()
    requirements = models.TextField(blank=True, help_text="Job requirements and qualifications")
    company = models.CharField(max_length=200, blank=True)
    
    # Salary
    salary = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    currency = models.CharField(max_length=3, default="USD")
    
    # Location
    address = models.CharField(max_length=300, blank=True)
    location = models.CharField(max_length=200, blank=True)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    
    # Contact
    contact_phone = models.CharField(max_length=20, blank=True)
    contact_email = models.EmailField(blank=True)
    contact_name = models.CharField(max_length=100, blank=True)
    
    # Agent
    agent = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='job_listings', limit_choices_to={'is_agent_certified': True}, help_text="Certified agent handling this listing")
    
    # Media
    featured_image = models.ImageField(upload_to='jobs/', null=True, blank=True)
    images = models.JSONField(default=list, blank=True)
    
    # Job-specific fields
    job_type = models.CharField(max_length=50, choices=[
        ('full-time', 'Full-time'),
        ('part-time', 'Part-time'),
        ('contract', 'Contract'),
        ('temporary', 'Temporary'),
        ('internship', 'Internship'),
        ('freelance', 'Freelance'),
    ], default="full-time")
    experience_level = models.CharField(max_length=50, choices=[
        ('entry', 'Entry Level'),
        ('mid', 'Mid Level'),
        ('senior', 'Senior Level'),
        ('executive', 'Executive'),
        ('intern', 'Internship'),
    ], default="entry")
    features = models.JSONField(default=list, blank=True, help_text="Job features/benefits like Remote, Benefits, etc.")
    job_icon = models.CharField(max_length=50, default='briefcase-outline', help_text="Icon name for the job")
    job_category_id = models.IntegerField(null=True, blank=True, help_text="Reference to job category")
    
    # Status
    status = models.CharField(max_length=20, choices=[
        ('active', 'Active'),
        ('filled', 'Filled'),
        ('closed', 'Closed'),
        ('expired', 'Expired'),
    ], default="active")
    available = models.BooleanField(default=True, help_text="Whether the job is still available (open) or filled")
    approved = models.BooleanField(default=False, help_text="Admin approval required before listing is visible")
    
    # Engagement
    views_count = models.PositiveIntegerField(default=0)
    likes_count = models.PositiveIntegerField(default=0)
    rating = models.DecimalField(max_digits=3, decimal_places=1, null=True, blank=True)
    reviews_count = models.PositiveIntegerField(default=0)
    rated_by = models.JSONField(default=list, blank=True)
    liked_by = models.JSONField(default=list, blank=True)
    
    # Dates
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    expires_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} - {self.company or 'No Company'}"

    def save(self, *args, **kwargs):
        # Sync available with status
        if self.status == 'filled':
            self.available = False
        elif self.status == 'active':
            self.available = True
        
        # Check if approved status changed from False to True
        was_approved = False
        if self.pk:
            try:
                old_instance = Job.objects.get(pk=self.pk)
                was_approved = not old_instance.approved and self.approved
            except Job.DoesNotExist:
                pass
        
        super().save(*args, **kwargs)
        
        # Create notification after save to avoid transaction issues
        if was_approved:
            try:
                from django.db import transaction
                from api.models import EnhancedNotification
                
                def create_notification():
                    EnhancedNotification.objects.create(
                        recipient=self.user,
                        sender=None,  # System notification
                        notification_type='listing_approved',
                        title='Job Posting Approved',
                        message=f'Your job posting "{self.title}" has been approved and is now visible to other users.',
                        priority='normal',
                        content_type='job',
                        object_id=None,  # Job uses integer ID, not UUID
                        action_url=f'/jobs/{self.id}',
                    )
                
                # Use on_commit to ensure notification is created after transaction commits
                transaction.on_commit(create_notification)
            except Exception as e:
                print(f"Error creating approval notification: {e}")


class Institution(models.Model):
    """Separate model for institution listings"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="institutions")
    name = models.CharField(max_length=200)
    description = models.TextField()
    institution_type = models.CharField(max_length=50, choices=[
        ('school', 'School'),
        ('university', 'University'),
        ('college', 'College'),
        ('hospital', 'Hospital'),
        ('clinic', 'Clinic'),
        ('government', 'Government Office'),
        ('ngo', 'NGO'),
        ('other', 'Other'),
    ], default="other")
    
    # Location
    address = models.CharField(max_length=300)
    location = models.CharField(max_length=200, blank=True)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    
    # Contact
    contact_phone = models.CharField(max_length=20, blank=True)
    contact_email = models.EmailField(blank=True)
    website = models.URLField(blank=True)
    
    # Media
    featured_image = models.ImageField(upload_to='institutions/', null=True, blank=True)
    images = models.JSONField(default=list, blank=True)
    
    # Institution-specific fields
    established_year = models.PositiveIntegerField(null=True, blank=True)
    accreditation = models.CharField(max_length=200, blank=True)
    services = models.JSONField(default=list, blank=True)
    facilities = models.JSONField(default=list, blank=True)
    
    # Status
    status = models.CharField(max_length=20, choices=[
        ('active', 'Active'),
        ('inactive', 'Inactive'),
        ('pending', 'Pending Approval'),
    ], default="active")
    approved = models.BooleanField(default=False, help_text="Admin approval required before listing is visible")
    
    # Engagement
    views_count = models.PositiveIntegerField(default=0)
    likes_count = models.PositiveIntegerField(default=0)
    rating = models.DecimalField(max_digits=3, decimal_places=1, null=True, blank=True)
    reviews_count = models.PositiveIntegerField(default=0)
    rated_by = models.JSONField(default=list, blank=True)
    
    # Dates
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} - {self.institution_type}"
    
    def save(self, *args, **kwargs):
        # Check if approved status changed from False to True
        was_approved = False
        if self.pk:
            try:
                old_instance = Institution.objects.get(pk=self.pk)
                was_approved = not old_instance.approved and self.approved
            except Institution.DoesNotExist:
                pass
        
        super().save(*args, **kwargs)
        
        # Create notification after save to avoid transaction issues
        if was_approved:
            try:
                from django.db import transaction
                from api.models import EnhancedNotification
                
                def create_notification():
                    # object_id can be None or string for non-UUID models
                    EnhancedNotification.objects.create(
                        recipient=self.user,
                        sender=None,  # System notification
                        notification_type='listing_approved',
                        title='Institution Approved',
                        message=f'Your institution listing "{self.name}" has been approved and is now visible to other users.',
                        priority='normal',
                        content_type='institution',
                        object_id=None,  # Institution uses integer ID, not UUID
                        action_url=f'/institutions/{self.id}',
                    )
                
                # Use on_commit to ensure notification is created after transaction commits
                transaction.on_commit(create_notification)
            except Exception as e:
                print(f"Error creating approval notification: {e}")


class SportsEvent(models.Model):
    """Separate model for sports event listings"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="sports_events")
    title = models.CharField(max_length=200)
    description = models.TextField()
    sport_type = models.CharField(max_length=100)
    
    # Location
    venue = models.CharField(max_length=200)
    address = models.CharField(max_length=300, blank=True)
    location = models.CharField(max_length=200, blank=True)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    
    # Contact
    contact_phone = models.CharField(max_length=20, blank=True)
    contact_email = models.EmailField(blank=True)
    contact_name = models.CharField(max_length=100, blank=True)
    
    # Media
    featured_image = models.ImageField(upload_to='sports_events/', null=True, blank=True)
    images = models.JSONField(default=list, blank=True)
    
    # Event-specific fields
    event_type = models.CharField(max_length=50, choices=[
        ('tournament', 'Tournament'),
        ('match', 'Match'),
        ('training', 'Training Session'),
        ('league', 'League'),
        ('friendly', 'Friendly Game'),
    ], default="match")
    skill_level = models.CharField(max_length=20, choices=[
        ('beginner', 'Beginner'),
        ('intermediate', 'Intermediate'),
        ('advanced', 'Advanced'),
        ('professional', 'Professional'),
    ], default="intermediate")
    max_participants = models.PositiveIntegerField(null=True, blank=True)
    registration_fee = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    currency = models.CharField(max_length=3, default="USD")
    
    # Timing
    start_date = models.DateTimeField()
    end_date = models.DateTimeField(null=True, blank=True)
    registration_deadline = models.DateTimeField(null=True, blank=True)
    
    # Status
    status = models.CharField(max_length=20, choices=[
        ('upcoming', 'Upcoming'),
        ('ongoing', 'Ongoing'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ], default="upcoming")
    
    # Engagement
    views_count = models.PositiveIntegerField(default=0)
    likes_count = models.PositiveIntegerField(default=0)
    participants_count = models.PositiveIntegerField(default=0)
    
    # Dates
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} - {self.sport_type}"


class ExploreItem(models.Model):
    """Separate model for explore screen items (general marketplace items)"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="explore_items")
    title = models.CharField(max_length=200)
    description = models.TextField()
    price = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    currency = models.CharField(max_length=3, default="USD")
    
    # Location
    address = models.CharField(max_length=300, blank=True)
    location = models.CharField(max_length=200, blank=True)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    
    # Contact
    contact_phone = models.CharField(max_length=20, blank=True)
    contact_email = models.EmailField(blank=True)
    contact_name = models.CharField(max_length=100, blank=True)
    
    # Media
    featured_image = models.ImageField(upload_to='explore_items/', null=True, blank=True)
    images = models.JSONField(default=list, blank=True)
    
    # Explore-specific fields
    item_type = models.CharField(max_length=50, choices=[
        ('looking_for', 'Looking For'),
        ('offering', 'Offering'),
        ('selling', 'Selling'),
        ('buying', 'Buying'),
        ('trading', 'Trading'),
        ('free', 'Free'),
    ], default="offering")
    category = models.CharField(max_length=100, blank=True)
    condition = models.CharField(max_length=50, choices=[
        ('new', 'New'),
        ('like_new', 'Like New'),
        ('good', 'Good'),
        ('fair', 'Fair'),
        ('poor', 'Poor'),
    ], default="good")
    text_background_color = models.CharField(max_length=7, default='#3b82f6', help_text="Hex color code for text background")
    
    # Status
    status = models.CharField(max_length=20, choices=[
        ('active', 'Active'),
        ('sold', 'Sold'),
        ('taken', 'Taken'),
        ('expired', 'Expired'),
    ], default="active")
    approved = models.BooleanField(default=False, help_text="Admin approval required before listing is visible")
    
    # Engagement
    views_count = models.PositiveIntegerField(default=0)
    likes_count = models.PositiveIntegerField(default=0)
    dislikes_count = models.PositiveIntegerField(default=0)
    offers_count = models.PositiveIntegerField(default=0)
    comments_count = models.PositiveIntegerField(default=0)
    liked_by = models.JSONField(default=list, blank=True, help_text="List of user IDs who liked this item")
    disliked_by = models.JSONField(default=list, blank=True, help_text="List of user IDs who disliked this item")
    
    # Dates
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    expires_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} - {self.item_type}"
    
    def save(self, *args, **kwargs):
        # Check if approved status changed from False to True
        was_approved = False
        is_new_item = self.pk is None
        
        if self.pk:
            try:
                old_instance = ExploreItem.objects.get(pk=self.pk)
                was_approved = not old_instance.approved and self.approved
            except ExploreItem.DoesNotExist:
                pass
        
        super().save(*args, **kwargs)
        
        # Create notification after save to avoid transaction issues
        if was_approved or (is_new_item and self.approved):
            try:
                from django.db import transaction
                from api.models import EnhancedNotification
                from django.contrib.auth import get_user_model
                
                User = get_user_model()
                
                def create_notifications():
                    # Notify the item owner
                    EnhancedNotification.objects.create(
                        recipient=self.user,
                        sender=None,  # System notification
                        notification_type='content_approved',
                        title='Item Approved',
                        message=f'Your item listing "{self.title}" has been approved and is now visible to other users.',
                        priority='normal',
                        content_type='explore_item',
                        object_id=str(self.id),
                        action_url=f'/explore-items/{self.id}',
                    )
                    
                    # Notify users with matching preferences
                    # Get all active users and filter by preferences
                    all_users = User.objects.filter(is_active=True).exclude(id=self.user.id)
                    
                    for user in all_users:
                        user_prefs = user.preferences or {}
                        user_categories = user_prefs.get('categories', [])
                        user_item_types = user_prefs.get('item_types', [])
                        
                        # Check if user has matching category and item type
                        category_match = self.category in user_categories if user_categories else False
                        item_type_match = self.item_type in user_item_types if user_item_types else False
                        
                        if category_match and item_type_match:
                            # Check if user has notifications enabled
                            from api.models import NotificationPreference
                            notification_pref = NotificationPreference.objects.filter(
                                user=user,
                                notification_type='explore_item_match',
                                channel='push',
                                is_enabled=True
                            ).first()
                            
                            # If no preference exists, default to enabled
                            if notification_pref is None or notification_pref.is_enabled:
                                EnhancedNotification.objects.create(
                                    recipient=user,
                                    sender=None,
                                    notification_type='listing_interest',
                                    title=f'New {self.get_item_type_display()} in {self.category}',
                                    message=f'Someone posted "{self.title}" that matches your interests.',
                                    priority='normal',
                                    content_type='explore_item',
                                    object_id=str(self.id),
                                    action_url=f'/explore-items/{self.id}',
                                )
                
                # Use on_commit to ensure notifications are created after transaction commits
                transaction.on_commit(create_notification)
            except Exception as e:
                print(f"Error creating approval notification: {e}")
