from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import (
    User, Location, CommunityStats, PhoneOTP, EmailOTP, BankAccount, 
    Category, Listing, Event, EventRegistration, BlogPost, Comment, 
    Discussion, Advertisement, DeliveryRequest, Donation, DonationContribution,
    Message, Notification, AuditLog, ApiClientKey, VehicleCategory,
    BlogCategory, BusinessCategory, JobCategory, PropertyCategory,
    AuctionCategory, SportsCategory, PostCategory, EventCategory, ListingCategory,
    UserInteraction, NotificationPreference, EnhancedNotification, 
    NotificationTemplate, NotificationBatch, NotificationAnalytics,
    HouseRental, Auction, VehicleHire, Job, Institution, SportsEvent, ExploreItem,
    PaymentConfig, AgentApplication
)

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    last_login_ip = serializers.CharField(required=False, allow_null=True, allow_blank=True, read_only=True)
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name', 'phone',
            'user_type', 'is_verified', 'is_phone_verified', 'is_email_verified',
            'profile_picture', 'bio', 'date_of_birth', 'gender', 'location',
            'address', 'latitude', 'longitude', 'guest_id', 'device_id',
            'business_name', 'business_type', 'business_license', 'is_business_verified',
            'show_verified_badge', 'preferences', 'social_links', 'credit_balance', 'registration_date',
            'last_login_ip', 'last_seen', 'is_active_in_community',
            'is_agent', 'is_agent_certified', 'agent_discoverable', 'agent_license_number', 'agent_application_status'
        ]
        read_only_fields = ['id', 'registration_date', 'last_login_ip', 'last_seen']


class SimpleUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            'id', 'username', 'first_name', 'last_name', 'user_type', 
            'profile_picture', 'business_name', 'is_verified', 'show_verified_badge', 'is_business_verified',
            'is_agent_certified', 'agent_discoverable', 'phone', 'email'
        ]


class LocationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Location
        fields = [
            'id', 'name', 'code', 'latitude', 'longitude', 'address', 
            'city', 'state', 'country', 'postal_code', 'is_active', 'created_at'
        ]


class CommunityStatsSerializer(serializers.ModelSerializer):
    class Meta:
        model = CommunityStats
        fields = [
            'id', 'date', 'total_users', 'total_businesses', 'total_listings',
            'total_events', 'new_registrations', 'active_users'
        ]


class PhoneOTPSerializer(serializers.ModelSerializer):
    class Meta:
        model = PhoneOTP
        fields = ['phone', 'otp_code', 'is_verified', 'created_at', 'purpose', 'attempts']
        read_only_fields = ['created_at']


class EmailOTPSerializer(serializers.ModelSerializer):
    class Meta:
        model = EmailOTP
        fields = ['email', 'otp_code', 'is_verified', 'created_at', 'purpose', 'attempts']
        read_only_fields = ['created_at']


class BankAccountSerializer(serializers.ModelSerializer):
    class Meta:
        model = BankAccount
        fields = [
            'id', 'account_type', 'account_name', 'account_number',
            'bank_name', 'branch_name', 'is_primary', 'verified',
            'verification_documents'
        ]


# Community App Serializers

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = [
            'id', 'name', 'description', 'icon', 'color', 'parent', 
            'is_active', 'created_at'
        ]


class ListingSerializer(serializers.ModelSerializer):
    user = SimpleUserSerializer(read_only=True)
    agent = SimpleUserSerializer(read_only=True)
    category = CategorySerializer(read_only=True)
    business_category = serializers.SerializerMethodField()
    location = LocationSerializer(read_only=True)

    # Write-only IDs for creation/update
    user_id = serializers.PrimaryKeyRelatedField(queryset=User.objects.all(), source='user', write_only=True, required=True)
    category_id = serializers.PrimaryKeyRelatedField(queryset=Category.objects.all(), source='category', write_only=True, required=False, allow_null=True)
    business_category_id = serializers.PrimaryKeyRelatedField(queryset=BusinessCategory.objects.all(), source='business_category', write_only=True, required=False, allow_null=True)
    location_id = serializers.PrimaryKeyRelatedField(queryset=Location.objects.all(), source='location', write_only=True, required=False, allow_null=True)
    agent_id = serializers.PrimaryKeyRelatedField(queryset=User.objects.filter(is_agent_certified=True), source='agent', write_only=True, required=False, allow_null=True)
    
    def get_business_category(self, obj):
        if obj.business_category:
            return {
                'id': obj.business_category.id,
                'name': obj.business_category.name,
                'description': obj.business_category.description,
                'icon': obj.business_category.icon,
                'color': obj.business_category.color,
                'is_active': obj.business_category.is_active,
                'created_at': obj.business_category.created_at
            }
        return None
    
    class Meta:
        model = Listing
        fields = [
            'id', 'user', 'agent', 'category', 'business_category', 'listing_type', 'title', 'description',
            'price', 'currency', 'location', 'address', 'latitude', 'longitude',
            'contact_phone', 'contact_email', 'contact_name', 'images', 'videos', 'sub_images',
            'featured_image', 'status', 'is_featured', 'is_verified', 'approved', 'views_count', 'likes_count',
            'rating', 'reviews_count', 'created_at', 'updated_at', 'expires_at',
            # House-specific fields
            'bedrooms', 'bathrooms', 'area', 'furnished', 'parking', 'garden', 'security', 'wifi', 'air_conditioning',
            # Flexible attributes for type-specific data
            'attributes',
            # write-only ids
            'user_id', 'agent_id', 'category_id', 'business_category_id', 'location_id'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'views_count', 'likes_count', 'rating', 'reviews_count']


class EventSerializer(serializers.ModelSerializer):
    organizer = SimpleUserSerializer(read_only=True)
    category = CategorySerializer(read_only=True)
    location = LocationSerializer(read_only=True)

    # Write-only IDs
    organizer_id = serializers.PrimaryKeyRelatedField(queryset=User.objects.all(), source='organizer', write_only=True, required=True)
    category_id = serializers.PrimaryKeyRelatedField(queryset=Category.objects.all(), source='category', write_only=True, required=False, allow_null=True)
    location_id = serializers.PrimaryKeyRelatedField(queryset=Location.objects.all(), source='location', write_only=True, required=False, allow_null=True)
    
    class Meta:
        model = Event
        fields = [
            'id', 'organizer', 'title', 'description', 'event_type', 'category',
            'start_date', 'end_date', 'is_recurring', 'recurrence_pattern',
            'location', 'venue_name', 'address', 'latitude', 'longitude',
            'max_participants', 'current_participants', 'entry_fee', 'currency',
            'images', 'contact_phone', 'contact_email', 'is_published',
            'is_verified', 'is_reported', 'views_count', 'attendees_count', 'created_at', 'updated_at',
            'organizer_id', 'category_id', 'location_id'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'views_count', 'attendees_count', 'is_reported']


class EventRegistrationSerializer(serializers.ModelSerializer):
    event = EventSerializer(read_only=True)
    user = SimpleUserSerializer(read_only=True)

    class Meta:
        model = EventRegistration
        fields = [
            'id', 'event', 'user', 'registration_date', 'status', 'notes'
        ]
        read_only_fields = ['id', 'registration_date']


class BlogCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = BlogCategory
        fields = ['id', 'name', 'description', 'icon', 'color', 'is_active', 'created_at']


class BlogPostSerializer(serializers.ModelSerializer):
    author = SimpleUserSerializer(read_only=True)
    category = BlogCategorySerializer(read_only=True)

    # Write-only IDs
    author_id = serializers.PrimaryKeyRelatedField(queryset=User.objects.all(), source='author', write_only=True, required=True)
    category_id = serializers.PrimaryKeyRelatedField(queryset=BlogCategory.objects.all(), source='category', write_only=True, required=True)
    
    class Meta:
        model = BlogPost
        fields = [
            'id', 'author', 'category', 'title', 'slug', 'content', 'excerpt',
            'featured_image', 'images', 'meta_description', 'tags', 'is_published',
            'is_featured', 'views_count', 'likes_count', 'comments_count',
            'created_at', 'updated_at', 'published_at',
            'author_id', 'category_id'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'views_count', 'likes_count', 'comments_count']


class CommentSerializer(serializers.ModelSerializer):
    user = SimpleUserSerializer(read_only=True)
    user_id = serializers.PrimaryKeyRelatedField(queryset=User.objects.all(), source='user', write_only=True, required=True)
    
    class Meta:
        model = Comment
        fields = [
            'id', 'user', 'user_id', 'content_type', 'object_id', 'content', 'image', 'parent',
            'likes_count', 'is_approved', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'likes_count']


class DiscussionSerializer(serializers.ModelSerializer):
    user = SimpleUserSerializer(read_only=True)
    category = CategorySerializer(read_only=True)

    user_id = serializers.PrimaryKeyRelatedField(queryset=User.objects.all(), source='user', write_only=True, required=True)
    category_id = serializers.PrimaryKeyRelatedField(queryset=Category.objects.all(), source='category', write_only=True, required=True)
    
    class Meta:
        model = Discussion
        fields = [
            'id', 'user', 'category', 'title', 'content', 'tags', 'is_pinned',
            'is_locked', 'views_count', 'replies_count', 'last_activity', 'created_at',
            'user_id', 'category_id'
        ]
        read_only_fields = ['id', 'created_at', 'last_activity', 'views_count', 'replies_count']


class AdvertisementSerializer(serializers.ModelSerializer):
    advertiser = SimpleUserSerializer(read_only=True)
    target_locations = LocationSerializer(many=True, read_only=True)
    target_categories = CategorySerializer(many=True, read_only=True)
    
    class Meta:
        model = Advertisement
        fields = [
            'id', 'advertiser', 'ad_type', 'title', 'content', 'description', 'image', 'video', 'link_url',
            'cta_button_text', 'icon', 'icon_color', 'position', 'phone_number', 'whatsapp_number',
            'target_locations', 'target_categories', 'target_item_types', 'start_date', 'end_date',
            'budget', 'spent_amount', 'impressions', 'clicks', 'unique_users_count', 'is_active', 'created_at'
        ]
        read_only_fields = ['id', 'created_at', 'impressions', 'clicks', 'unique_users_count']


class DeliveryRequestSerializer(serializers.ModelSerializer):
    requester = SimpleUserSerializer(read_only=True)
    deliverer = SimpleUserSerializer(read_only=True)
    
    class Meta:
        model = DeliveryRequest
        fields = [
            'id', 'requester', 'deliverer', 'pickup_address', 'delivery_address',
            'pickup_latitude', 'pickup_longitude', 'delivery_latitude', 'delivery_longitude',
            'item_description', 'item_value', 'special_instructions', 'delivery_fee',
            'currency', 'status', 'requested_at', 'accepted_at', 'completed_at', 'estimated_delivery'
        ]
        read_only_fields = ['id', 'requested_at']


class DonationSerializer(serializers.ModelSerializer):
    donor = SimpleUserSerializer(read_only=True)
    category = CategorySerializer(read_only=True)

    donor_id = serializers.PrimaryKeyRelatedField(queryset=User.objects.all(), source='donor', write_only=True, required=True)
    category_id = serializers.PrimaryKeyRelatedField(queryset=Category.objects.all(), source='category', write_only=True, required=True)
    
    class Meta:
        model = Donation
        fields = [
            'id', 'donor', 'title', 'description', 'target_amount', 'current_amount',
            'currency', 'cause', 'category', 'images', 'featured_image', 'is_active',
            'is_verified', 'end_date', 'created_at', 'updated_at',
            'donor_id', 'category_id'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class DonationContributionSerializer(serializers.ModelSerializer):
    donation = DonationSerializer(read_only=True)
    contributor = SimpleUserSerializer(read_only=True)
    
    class Meta:
        model = DonationContribution
        fields = [
            'id', 'donation', 'contributor', 'amount', 'currency', 'message',
            'is_anonymous', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


# Keep essential serializers for community app


class MessageSerializer(serializers.ModelSerializer):
    sender = SimpleUserSerializer(read_only=True)
    receiver = SimpleUserSerializer(read_only=True)
    
    class Meta:
        model = Message
        fields = [
            'id', 'sender', 'receiver', 'subject', 'body', 'message_type',
            'is_read', 'created_at', 'email_sent', 'sms_sent', 'in_app_delivered'
        ]
        read_only_fields = ['id', 'created_at']


class NotificationSerializer(serializers.ModelSerializer):
    user = SimpleUserSerializer(read_only=True)
    
    class Meta:
        model = Notification
        fields = [
            'id', 'user', 'notification_type', 'title', 'message',
            'is_read', 'created_at', 'action_url', 'related_object_type', 'related_object_id'
        ]
        read_only_fields = ['id', 'created_at']


class AuditLogSerializer(serializers.ModelSerializer):
    user = SimpleUserSerializer(read_only=True)
    
    class Meta:
        model = AuditLog
        fields = [
            'id', 'user', 'action_type', 'model_name', 'object_id',
            'details', 'ip_address', 'timestamp', 'user_agent'
        ]
        read_only_fields = ['id', 'timestamp']


class ApiClientKeySerializer(serializers.ModelSerializer):
    class Meta:
        model = ApiClientKey
        fields = ['id', 'key', 'created_at']
        read_only_fields = ['id', 'created_at']


# Simplified serializers for mobile app
class SimpleListingSerializer(serializers.ModelSerializer):
    user = SimpleUserSerializer(read_only=True)
    category_name = serializers.CharField(source='category.name', read_only=True)
    
    class Meta:
        model = Listing
        fields = [
            'id', 'title', 'description', 'listing_type', 'price', 'currency',
            'address', 'images', 'status', 'is_featured', 'is_verified',
            'views_count', 'likes_count', 'created_at', 'user', 'category_name'
        ]


class SimpleEventSerializer(serializers.ModelSerializer):
    organizer = SimpleUserSerializer(read_only=True)
    category_name = serializers.CharField(source='category.name', read_only=True)
    
    class Meta:
        model = Event
        fields = [
            'id', 'title', 'description', 'event_type', 'category_name',
            'start_date', 'end_date', 'venue_name', 'address', 'entry_fee',
            'currency', 'is_published', 'views_count', 'created_at', 'organizer'
        ]


class SimpleBlogPostSerializer(serializers.ModelSerializer):
    author = SimpleUserSerializer(read_only=True)
    category_name = serializers.CharField(source='category.name', read_only=True)
    
    class Meta:
        model = BlogPost
        fields = [
            'id', 'title', 'excerpt', 'featured_image', 'is_published',
            'is_featured', 'views_count', 'likes_count', 'comments_count',
            'created_at', 'author', 'category_name', 'trending_score',
            'recent_activity_score', 'is_trending', 'last_activity_at',
            'institution', 'read_time', 'published_at'
        ]


class SimpleMessageSerializer(serializers.ModelSerializer):
    sender = SimpleUserSerializer(read_only=True)
    receiver = SimpleUserSerializer(read_only=True)
    
    class Meta:
        model = Message
        fields = [
            'id', 'sender', 'receiver', 'subject', 'body', 'message_type',
            'is_read', 'created_at'
        ]


# Category Serializers
class BusinessCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = BusinessCategory
        fields = ['id', 'name', 'description', 'icon', 'color', 'is_active', 'created_at']


class JobCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = JobCategory
        fields = ['id', 'name', 'description', 'icon', 'color', 'is_active', 'created_at']


class PropertyCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = PropertyCategory
        fields = ['id', 'name', 'description', 'icon', 'color', 'is_active', 'created_at']


class AuctionCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = AuctionCategory
        fields = ['id', 'name', 'description', 'icon', 'color', 'is_active', 'created_at']


class SportsCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = SportsCategory
        fields = ['id', 'name', 'description', 'icon', 'color', 'is_active', 'created_at']


class PostCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = PostCategory
        fields = ['id', 'name', 'description', 'icon', 'color', 'is_active', 'created_at']


class EventCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = EventCategory
        fields = ['id', 'name', 'description', 'icon', 'color', 'is_active', 'created_at']


class ListingCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = ListingCategory
        fields = ['id', 'name', 'description', 'icon', 'color', 'is_active', 'created_at']


class VehicleCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = VehicleCategory
        fields = ['id', 'make', 'model', 'capacity_seats', 'max_kg_gross_mass']


# Enhanced Notification System Serializers

class UserInteractionSerializer(serializers.ModelSerializer):
    user = SimpleUserSerializer(read_only=True)
    
    class Meta:
        model = UserInteraction
        fields = [
            'id', 'user', 'interaction_type', 'content_type', 'object_id',
            'metadata', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class NotificationPreferenceSerializer(serializers.ModelSerializer):
    class Meta:
        model = NotificationPreference
        fields = [
            'id', 'user', 'notification_type', 'channel', 'is_enabled',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class EnhancedNotificationSerializer(serializers.ModelSerializer):
    sender = SimpleUserSerializer(read_only=True)
    recipient = SimpleUserSerializer(read_only=True)
    
    class Meta:
        model = EnhancedNotification
        fields = [
            'id', 'recipient', 'sender', 'notification_type', 'title', 'message',
            'priority', 'content_type', 'object_id', 'action_url', 'metadata',
            'is_read', 'read_at', 'push_sent', 'email_sent', 'sms_sent',
            'in_app_delivered', 'firebase_message_id', 'firebase_topic',
            'scheduled_at', 'expires_at', 'created_at'
        ]
        read_only_fields = [
            'id', 'read_at', 'push_sent', 'email_sent', 'sms_sent',
            'firebase_message_id', 'firebase_topic', 'created_at'
        ]


class NotificationTemplateSerializer(serializers.ModelSerializer):
    class Meta:
        model = NotificationTemplate
        fields = [
            'id', 'notification_type', 'channel', 'title_template',
            'message_template', 'variables', 'is_active', 'priority',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class NotificationBatchSerializer(serializers.ModelSerializer):
    target_users = SimpleUserSerializer(many=True, read_only=True)
    
    class Meta:
        model = NotificationBatch
        fields = [
            'id', 'batch_type', 'title', 'message', 'scheduled_at',
            'is_sent', 'sent_at', 'target_users', 'target_criteria',
            'total_sent', 'total_failed', 'created_at'
        ]
        read_only_fields = [
            'id', 'is_sent', 'sent_at', 'total_sent', 'total_failed', 'created_at'
        ]


class NotificationAnalyticsSerializer(serializers.ModelSerializer):
    class Meta:
        model = NotificationAnalytics
        fields = [
            'id', 'date', 'notification_type', 'channel', 'total_sent',
            'total_delivered', 'total_opened', 'total_clicked',
            'delivery_rate', 'open_rate', 'click_rate', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


# Notification Creation Serializers

class CreateNotificationSerializer(serializers.Serializer):
    """Serializer for creating notifications"""
    recipient_id = serializers.UUIDField()
    notification_type = serializers.ChoiceField(choices=EnhancedNotification.NOTIFICATION_TYPES)
    title = serializers.CharField(max_length=200)
    message = serializers.CharField()
    priority = serializers.ChoiceField(choices=EnhancedNotification.PRIORITY_LEVELS, default='normal')
    content_type = serializers.CharField(max_length=20, required=False)
    object_id = serializers.UUIDField(required=False)
    action_url = serializers.URLField(required=False)
    metadata = serializers.JSONField(required=False)
    scheduled_at = serializers.DateTimeField(required=False)
    expires_at = serializers.DateTimeField(required=False)


class BulkNotificationSerializer(serializers.Serializer):
    """Serializer for bulk notifications"""
    recipient_ids = serializers.ListField(child=serializers.UUIDField())
    notification_type = serializers.ChoiceField(choices=EnhancedNotification.NOTIFICATION_TYPES)
    title = serializers.CharField(max_length=200)
    message = serializers.CharField()
    priority = serializers.ChoiceField(choices=EnhancedNotification.PRIORITY_LEVELS, default='normal')
    content_type = serializers.CharField(max_length=20, required=False)
    object_id = serializers.UUIDField(required=False)
    action_url = serializers.URLField(required=False)
    metadata = serializers.JSONField(required=False)
    scheduled_at = serializers.DateTimeField(required=False)
    expires_at = serializers.DateTimeField(required=False)


class NotificationStatsSerializer(serializers.Serializer):
    """Serializer for notification statistics"""
    total_notifications = serializers.IntegerField()
    unread_notifications = serializers.IntegerField()
    notifications_by_type = serializers.DictField()
    notifications_by_priority = serializers.DictField()


# =============================================================================
# SERIALIZERS FOR SEPARATE LISTING MODELS
# =============================================================================

class HouseRentalSerializer(serializers.ModelSerializer):
    user = SimpleUserSerializer(read_only=True)
    agent = SimpleUserSerializer(read_only=True)
    
    # Write-only IDs
    user_id = serializers.PrimaryKeyRelatedField(queryset=User.objects.all(), source='user', write_only=True, required=True)
    agent_id = serializers.PrimaryKeyRelatedField(queryset=User.objects.filter(is_agent_certified=True), source='agent', write_only=True, required=False, allow_null=True)
    
    class Meta:
        model = HouseRental
        fields = [
            'id', 'user', 'agent', 'title', 'description', 'price', 'currency',
            'address', 'location', 'latitude', 'longitude',
            'contact_phone', 'contact_email', 'contact_name',
            'featured_image', 'images',
            'bedrooms', 'bathrooms', 'area', 'furnished', 'parking', 
            'garden', 'security', 'wifi', 'air_conditioning',
            'water', 'electricity', 'durawall', 'ceiling', 'painted', 'tiled',
            'status', 'approved', 'views_count', 'likes_count', 'rating', 'reviews_count',
            'created_at', 'updated_at', 'expires_at',
            'user_id', 'agent_id'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'views_count', 'likes_count', 'rating', 'reviews_count']


class AuctionSerializer(serializers.ModelSerializer):
    user = SimpleUserSerializer(read_only=True)
    agent = SimpleUserSerializer(read_only=True)
    category = AuctionCategorySerializer(read_only=True)
    
    # Write-only IDs
    user_id = serializers.PrimaryKeyRelatedField(queryset=User.objects.all(), source='user', write_only=True, required=True)
    agent_id = serializers.PrimaryKeyRelatedField(queryset=User.objects.filter(is_agent_certified=True), source='agent', write_only=True, required=False, allow_null=True)
    category_id = serializers.PrimaryKeyRelatedField(queryset=AuctionCategory.objects.all(), source='category', write_only=True, required=False, allow_null=True)
    
    class Meta:
        model = Auction
        fields = [
            'id', 'user', 'agent', 'title', 'description', 'starting_price', 'current_bid', 'currency',
            'address', 'location', 'latitude', 'longitude',
            'contact_phone', 'contact_email', 'contact_name',
            'featured_image', 'images', 'category', 'condition',
            'status', 'approved', 'start_time', 'end_time',
            'views_count', 'likes_count', 'bids_count',
            'created_at', 'updated_at',
            'user_id', 'agent_id', 'category_id'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'views_count', 'likes_count', 'bids_count', 'current_bid']


class VehicleHireSerializer(serializers.ModelSerializer):
    user = SimpleUserSerializer(read_only=True)
    agent = SimpleUserSerializer(read_only=True)
    
    # Write-only IDs
    user_id = serializers.PrimaryKeyRelatedField(queryset=User.objects.all(), source='user', write_only=True, required=True)
    agent_id = serializers.PrimaryKeyRelatedField(queryset=User.objects.filter(is_agent_certified=True), source='agent', write_only=True, required=False, allow_null=True)
    
    class Meta:
        model = VehicleHire
        fields = [
            'id', 'user', 'agent', 'title', 'description', 'price_per_day', 'currency',
            'address', 'location', 'latitude', 'longitude',
            'contact_phone', 'contact_email', 'contact_name',
            'featured_image', 'images',
            'make', 'model', 'year', 'vehicle_type', 'fuel_type', 'transmission', 'seats',
            'status', 'approved', 'views_count', 'likes_count', 'rating', 'reviews_count',
            'created_at', 'updated_at',
            'user_id', 'agent_id'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'views_count', 'likes_count', 'rating', 'reviews_count']


class JobSerializer(serializers.ModelSerializer):
    user = SimpleUserSerializer(read_only=True)
    agent = SimpleUserSerializer(read_only=True)
    
    # Write-only IDs
    user_id = serializers.PrimaryKeyRelatedField(queryset=User.objects.all(), source='user', write_only=True, required=True)
    agent_id = serializers.PrimaryKeyRelatedField(queryset=User.objects.filter(is_agent_certified=True), source='agent', write_only=True, required=False, allow_null=True)
    
    class Meta:
        model = Job
        fields = [
            'id', 'user', 'agent', 'title', 'description', 'requirements', 'company',
            'salary', 'currency',
            'address', 'location', 'latitude', 'longitude',
            'contact_phone', 'contact_email', 'contact_name',
            'featured_image', 'images',
            'job_type', 'experience_level', 'features', 'job_icon', 'job_category_id',
            'status', 'available', 'approved', 'views_count', 'likes_count', 'rating', 'reviews_count',
            'created_at', 'updated_at', 'expires_at',
            'user_id', 'agent_id'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'views_count', 'likes_count', 'rating', 'reviews_count']


class InstitutionSerializer(serializers.ModelSerializer):
    user = SimpleUserSerializer(read_only=True)
    
    # Write-only IDs
    user_id = serializers.PrimaryKeyRelatedField(queryset=User.objects.all(), source='user', write_only=True, required=True)
    
    class Meta:
        model = Institution
        fields = [
            'id', 'user', 'name', 'description', 'institution_type',
            'address', 'location', 'latitude', 'longitude',
            'contact_phone', 'contact_email', 'website',
            'featured_image', 'images',
            'established_year', 'accreditation', 'services', 'facilities',
            'status', 'approved', 'views_count', 'likes_count', 'rating', 'reviews_count',
            'created_at', 'updated_at',
            'user_id'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'views_count', 'likes_count', 'rating', 'reviews_count']


class SportsEventSerializer(serializers.ModelSerializer):
    user = SimpleUserSerializer(read_only=True)
    
    # Write-only IDs
    user_id = serializers.PrimaryKeyRelatedField(queryset=User.objects.all(), source='user', write_only=True, required=True)
    
    class Meta:
        model = SportsEvent
        fields = [
            'id', 'user', 'title', 'description', 'sport_type',
            'venue', 'address', 'location', 'latitude', 'longitude',
            'contact_phone', 'contact_email', 'contact_name',
            'featured_image', 'images',
            'event_type', 'skill_level', 'max_participants', 'registration_fee', 'currency',
            'start_date', 'end_date', 'registration_deadline',
            'status', 'views_count', 'likes_count', 'participants_count',
            'created_at', 'updated_at',
            'user_id'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'views_count', 'likes_count', 'participants_count']


class ExploreItemSerializer(serializers.ModelSerializer):
    user = SimpleUserSerializer(read_only=True)
    is_liked = serializers.SerializerMethodField()
    is_disliked = serializers.SerializerMethodField()
    
    def get_is_liked(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return str(request.user.id) in (obj.liked_by or [])
        return False
    
    def get_is_disliked(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return str(request.user.id) in (obj.disliked_by or [])
        return False
    
    # Write-only IDs
    user_id = serializers.PrimaryKeyRelatedField(queryset=User.objects.all(), source='user', write_only=True, required=True)
    
    class Meta:
        model = ExploreItem
        fields = [
            'id', 'user', 'title', 'description', 'price', 'currency',
            'address', 'location', 'latitude', 'longitude',
            'contact_phone', 'contact_email', 'contact_name',
            'featured_image', 'images',
            'item_type', 'category', 'condition', 'text_background_color',
            'status', 'approved', 'views_count', 'likes_count', 'dislikes_count', 'offers_count', 'comments_count',
            'created_at', 'updated_at', 'expires_at',
            'is_liked', 'is_disliked', 'user_id'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'views_count', 'likes_count', 'dislikes_count', 'offers_count', 'comments_count', 'is_liked', 'is_disliked']


# =============================================================================
# AGENT AND PAYMENT SERIALIZERS
# =============================================================================

class PaymentConfigSerializer(serializers.ModelSerializer):
    class Meta:
        model = PaymentConfig
        fields = ['id', 'service_type', 'payment_url', 'amount', 'currency', 'is_active', 'description', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class AgentApplicationSerializer(serializers.ModelSerializer):
    user = SimpleUserSerializer(read_only=True)
    payment_config = PaymentConfigSerializer(read_only=True)
    reviewed_by = SimpleUserSerializer(read_only=True)
    
    class Meta:
        model = AgentApplication
        fields = [
            'id', 'user', 'service_type', 'status', 'payment_config', 
            'payment_reference', 'payment_amount', 'payment_currency',
            'application_date', 'reviewed_at', 'reviewed_by', 'rejection_reason', 'notes'
        ]
        read_only_fields = ['id', 'application_date', 'reviewed_at']


class CertifiedAgentSerializer(serializers.ModelSerializer):
    """Serializer for listing certified agents"""
    class Meta:
        model = User
        fields = ['id', 'username', 'first_name', 'last_name', 'email', 'phone', 'agent_license_number', 'is_agent_certified', 'agent_discoverable']