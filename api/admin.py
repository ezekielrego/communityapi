from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import (
    User, Location, CommunityStats, PhoneOTP, EmailOTP, BankAccount,
    Category, Listing, Event, EventRegistration, BlogPost, Comment,
    Discussion, Advertisement, DeliveryRequest, Donation, DonationContribution,
    Message, Notification, AuditLog, ApiClientKey, EmailVerification,
    Agent, Vehicle, VehicleCategory, BlogCategory, BusinessCategory,
    JobCategory, PropertyCategory, AuctionCategory, SportsCategory,
    PostCategory, EventCategory, ListingCategory,
    UserInteraction, NotificationPreference, EnhancedNotification,
    NotificationTemplate, NotificationBatch, NotificationAnalytics,
    HouseRental, Auction, VehicleHire, Job, Institution, SportsEvent, ExploreItem,
    PaymentConfig, AgentApplication
)

# Custom User Admin
@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'user_type', 'is_agent', 'is_agent_certified', 'is_phone_verified', 'is_email_verified', 'show_verified_badge', 'registration_date')
    list_filter = ('user_type', 'is_agent', 'is_agent_certified', 'agent_application_status', 'is_phone_verified', 'is_email_verified', 'show_verified_badge', 'is_staff', 'is_superuser', 'registration_date')
    search_fields = ('username', 'email', 'first_name', 'last_name', 'phone', 'business_name', 'guest_id', 'agent_license_number')
    ordering = ('-registration_date',)
    
    fieldsets = UserAdmin.fieldsets + (
        ('Community Information', {
            'fields': ('user_type', 'is_phone_verified', 'is_email_verified', 'profile_picture', 'phone', 'bio', 'date_of_birth', 'gender')
        }),
        ('Agent Information', {
            'fields': ('is_agent', 'is_agent_certified', 'agent_license_number', 'agent_application_status'),
        }),
        ('Location', {
            'fields': ('location', 'address', 'latitude', 'longitude'),
            'classes': ('collapse',)
        }),
        ('Business Information', {
            'fields': ('business_name', 'business_type', 'business_license', 'is_business_verified'),
            'classes': ('collapse',)
        }),
        ('Guest User', {
            'fields': ('guest_id', 'device_id'),
            'classes': ('collapse',)
        }),
        ('Preferences', {
            'fields': ('preferences', 'social_links', 'is_active_in_community'),
            'classes': ('collapse',)
        }),
        ('Badge Settings', {
            'fields': ('show_verified_badge',),
            'classes': ('collapse',)
        }),
    )

# Location Admin
@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    list_display = ('name', 'city', 'state', 'country', 'is_active')
    list_filter = ('is_active', 'state', 'country')
    search_fields = ('name', 'city', 'state', 'country', 'address')

# Community Stats Admin
@admin.register(CommunityStats)
class CommunityStatsAdmin(admin.ModelAdmin):
    list_display = ('date', 'total_users', 'total_businesses', 'total_listings', 'total_events', 'new_registrations')
    list_filter = ('date',)
    ordering = ('-date',)

# Phone OTP Admin
@admin.register(PhoneOTP)
class PhoneOTPAdmin(admin.ModelAdmin):
    list_display = ('phone', 'otp_code', 'is_verified', 'purpose', 'attempts', 'created_at')
    list_filter = ('is_verified', 'purpose', 'created_at')
    search_fields = ('phone',)
    ordering = ('-created_at',)

# Email OTP Admin
@admin.register(EmailOTP)
class EmailOTPAdmin(admin.ModelAdmin):
    list_display = ('email', 'otp_code', 'is_verified', 'purpose', 'attempts', 'created_at')
    list_filter = ('is_verified', 'purpose', 'created_at')
    search_fields = ('email',)
    ordering = ('-created_at',)

# Bank Account Admin
@admin.register(BankAccount)
class BankAccountAdmin(admin.ModelAdmin):
    list_display = ('user', 'account_type', 'account_name', 'account_number', 'is_primary', 'verified')
    list_filter = ('account_type', 'is_primary', 'verified')
    search_fields = ('user__username', 'account_name', 'account_number')

# Category Admin
@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'description', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('name', 'description')

# Listing Admin
@admin.register(Listing)
class ListingAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'listing_type', 'price', 'currency', 'status', 'approved', 'is_featured', 'is_verified', 'is_reported_display', 'created_at')
    list_filter = ('listing_type', 'status', 'approved', 'is_featured', 'is_verified', 'created_at')
    list_editable = ('approved',)
    search_fields = ('title', 'description', 'user__username', 'user__business_name')
    ordering = ('-created_at',)
    
    def is_reported_display(self, obj):
        """Display if listing is reported"""
        if obj.attributes and obj.attributes.get('is_reported'):
            return '⚠️ Reported'
        return '-'
    is_reported_display.short_description = 'Reported'
    
    def get_queryset(self, request):
        """Allow filtering by reported status"""
        qs = super().get_queryset(request)
        if request.GET.get('reported') == 'true':
            from django.db.models import Q
            qs = qs.filter(Q(attributes__is_reported=True) | Q(attributes__has_key='is_reported'))
        return qs

# Event Admin
@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ('title', 'organizer', 'event_type', 'event_date', 'location', 'is_reported', 'created_at')
    list_filter = ('event_type', 'event_date', 'is_reported', 'created_at')
    search_fields = ('title', 'description', 'organizer__username', 'organizer__business_name', 'location')
    ordering = ('-created_at',)

# Event Registration Admin
@admin.register(EventRegistration)
class EventRegistrationAdmin(admin.ModelAdmin):
    list_display = ('user', 'event', 'registration_date', 'status')
    list_filter = ('status', 'registration_date')
    search_fields = ('user__username', 'event__title')
    ordering = ('-registration_date',)

# Blog Post Admin
@admin.register(BlogPost)
class BlogPostAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'category', 'is_published', 'is_featured', 'views_count', 'created_at')
    list_filter = ('is_published', 'is_featured', 'category', 'created_at')
    search_fields = ('title', 'content', 'author__username', 'author__business_name')
    ordering = ('-created_at',)

# Comment Admin
@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('user', 'content_type', 'object_id', 'content_short', 'is_approved', 'created_at')
    list_filter = ('is_approved', 'created_at', 'content_type')
    search_fields = ('user__username', 'content')
    ordering = ('-created_at',)
    
    def content_short(self, obj):
        return obj.content[:50] + "..." if len(obj.content) > 50 else obj.content
    content_short.short_description = 'Content'

# Discussion Admin
@admin.register(Discussion)
class DiscussionAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'category', 'is_pinned', 'is_locked', 'views_count', 'created_at')
    list_filter = ('is_pinned', 'is_locked', 'category', 'created_at')
    search_fields = ('title', 'content', 'user__username')
    ordering = ('-created_at',)

# Advertisement Admin
@admin.register(Advertisement)
class AdvertisementAdmin(admin.ModelAdmin):
    list_display = ('title', 'advertiser', 'ad_type', 'position', 'is_active', 'impressions', 'unique_users_count', 'clicks', 'budget', 'spent_amount', 'created_at')
    list_filter = ('ad_type', 'position', 'is_active', 'created_at')
    search_fields = ('title', 'content', 'description', 'advertiser__username', 'advertiser__business_name', 'phone_number', 'whatsapp_number')
    fieldsets = (
        ('Basic Information', {
            'fields': ('advertiser', 'ad_type', 'title', 'content', 'description', 'image', 'video')
        }),
        ('Desktop Ad Settings', {
            'fields': ('position', 'cta_button_text', 'icon', 'icon_color')
        }),
        ('Contact Actions', {
            'fields': ('link_url', 'phone_number', 'whatsapp_number')
        }),
        ('Targeting', {
            'fields': ('target_locations', 'target_categories', 'target_item_types')
        }),
        ('Campaign', {
            'fields': ('start_date', 'end_date', 'budget', 'spent_amount', 'last_spending_update', 'is_active')
        }),
        ('Performance', {
            'fields': ('impressions', 'unique_users_count', 'clicks'),
            'classes': ('collapse',)
        }),
    )
    ordering = ('-created_at',)

# Delivery Request Admin
@admin.register(DeliveryRequest)
class DeliveryRequestAdmin(admin.ModelAdmin):
    list_display = ('requester', 'item_description', 'status', 'delivery_fee', 'currency', 'requested_at')
    list_filter = ('status', 'requested_at')
    search_fields = ('item_description', 'requester__username')
    ordering = ('-requested_at',)

# Donation Admin
@admin.register(Donation)
class DonationAdmin(admin.ModelAdmin):
    list_display = ('title', 'donor', 'target_amount', 'currency', 'current_amount', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('title', 'description', 'donor__username', 'donor__business_name')
    ordering = ('-created_at',)

# Donation Contribution Admin
@admin.register(DonationContribution)
class DonationContributionAdmin(admin.ModelAdmin):
    list_display = ('contributor', 'donation', 'amount', 'currency', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('contributor__username', 'donation__title')
    ordering = ('-created_at',)

# Message Admin
@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('sender', 'receiver', 'subject', 'message_type', 'is_read', 'created_at')
    list_filter = ('message_type', 'is_read', 'created_at')
    search_fields = ('sender__username', 'receiver__username', 'subject')
    ordering = ('-created_at',)

# Notification Admin
@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('user', 'notification_type', 'title', 'is_read', 'created_at')
    list_filter = ('notification_type', 'is_read', 'created_at')
    search_fields = ('user__username', 'title')
    ordering = ('-created_at',)

# Audit Log Admin
@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ('user', 'action_type', 'model_name', 'object_id', 'timestamp')
    list_filter = ('action_type', 'model_name', 'timestamp')
    search_fields = ('user__username', 'model_name', 'object_id')
    ordering = ('-timestamp',)
    readonly_fields = ('id', 'timestamp')

# API Client Key Admin
@admin.register(ApiClientKey)
class ApiClientKeyAdmin(admin.ModelAdmin):
    list_display = ('key_short', 'created_at')
    ordering = ('-created_at',)
    readonly_fields = ('key', 'created_at')
    
    def key_short(self, obj):
        return f"{obj.key[:10]}..." if obj.key else "N/A"
    key_short.short_description = 'API Key'

# Email Verification Admin
@admin.register(EmailVerification)
class EmailVerificationAdmin(admin.ModelAdmin):
    list_display = ('user', 'token_short', 'used', 'created_at', 'expires_at')
    list_filter = ('used', 'created_at', 'expires_at')
    search_fields = ('user__username', 'user__email', 'token')
    ordering = ('-created_at',)
    readonly_fields = ('token', 'created_at', 'expires_at')
    
    def token_short(self, obj):
        return f"{obj.token[:10]}..." if obj.token else "N/A"
    token_short.short_description = 'Token'

# Agent Admin
@admin.register(Agent)
class AgentAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'phone', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('name', 'email', 'phone')
    ordering = ('-created_at',)

# Vehicle Admin
@admin.register(Vehicle)
class VehicleAdmin(admin.ModelAdmin):
    list_display = ('make', 'type', 'owner_name', 'surname', 'license_plate', 'verified', 'agent', 'last_updated')
    list_filter = ('make', 'type', 'verified', 'agent', 'last_updated')
    search_fields = ('make', 'type', 'owner_name', 'surname', 'license_plate', 'address', 'econetline', 'netoneline')
    ordering = ('-last_updated',)
    readonly_fields = ('last_updated',)
    
    fieldsets = (
        ('Vehicle Information', {
            'fields': ('make', 'type', 'license_plate')
        }),
        ('Owner Information', {
            'fields': ('owner_name', 'surname', 'address')
        }),
        ('Route Information', {
            'fields': ('route_from', 'route_to'),
            'classes': ('collapse',)
        }),
        ('Images', {
            'fields': ('owner_id_image', 'license_image', 'car_picture', 'profile_picture'),
            'classes': ('collapse',)
        }),
        ('Verification & Rating', {
            'fields': ('reliability_scale', 'verified', 'agent')
        }),
        ('Contact Information', {
            'fields': ('econetline', 'netoneline', 'other_dt'),
            'classes': ('collapse',)
        }),
        ('System Information', {
            'fields': ('password', 'last_updated'),
            'classes': ('collapse',)
        }),
    )

# Vehicle Category Admin
@admin.register(VehicleCategory)
class VehicleCategoryAdmin(admin.ModelAdmin):
    list_display = ('make', 'model', 'capacity_seats', 'max_kg_gross_mass')
    list_filter = ('make', 'capacity_seats')
    search_fields = ('make', 'model')
    ordering = ('make', 'model')

# Blog Category Admin
@admin.register(BlogCategory)
class BlogCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'description', 'icon', 'color', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('name', 'description')
    ordering = ('name',)

# Business Category Admin
@admin.register(BusinessCategory)
class BusinessCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'description', 'icon', 'color', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('name', 'description')
    ordering = ('name',)

# Job Category Admin
@admin.register(JobCategory)
class JobCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'description', 'icon', 'color', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('name', 'description')
    ordering = ('name',)

# Property Category Admin
@admin.register(PropertyCategory)
class PropertyCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'description', 'icon', 'color', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('name', 'description')
    ordering = ('name',)

# Auction Category Admin
@admin.register(AuctionCategory)
class AuctionCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'description', 'icon', 'color', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('name', 'description')
    ordering = ('name',)

# Sports Category Admin
@admin.register(SportsCategory)
class SportsCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'description', 'icon', 'color', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('name', 'description')
    ordering = ('name',)

# Post Category Admin
@admin.register(PostCategory)
class PostCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'description', 'icon', 'color', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('name', 'description')
    ordering = ('name',)

# Event Category Admin
@admin.register(EventCategory)
class EventCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'description', 'icon', 'color', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('name', 'description')
    ordering = ('name',)

# Listing Category Admin
@admin.register(ListingCategory)
class ListingCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'description', 'icon', 'color', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('name', 'description')
    ordering = ('name',)


# Enhanced Notification System Admin

@admin.register(UserInteraction)
class UserInteractionAdmin(admin.ModelAdmin):
    list_display = ('user', 'interaction_type', 'content_type', 'object_id', 'created_at')
    list_filter = ('interaction_type', 'content_type', 'created_at')
    search_fields = ('user__username', 'object_id')
    ordering = ('-created_at',)
    readonly_fields = ('id', 'created_at')


@admin.register(NotificationPreference)
class NotificationPreferenceAdmin(admin.ModelAdmin):
    list_display = ('user', 'notification_type', 'channel', 'is_enabled', 'created_at')
    list_filter = ('notification_type', 'channel', 'is_enabled', 'created_at')
    search_fields = ('user__username', 'notification_type')
    ordering = ('-created_at',)
    readonly_fields = ('created_at', 'updated_at')


@admin.register(EnhancedNotification)
class EnhancedNotificationAdmin(admin.ModelAdmin):
    list_display = ('recipient', 'sender', 'notification_type', 'title', 'priority', 'is_read', 'created_at')
    list_filter = ('notification_type', 'priority', 'is_read', 'created_at')
    search_fields = ('recipient__username', 'sender__username', 'title', 'message')
    ordering = ('-created_at',)
    readonly_fields = ('id', 'read_at', 'created_at')
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('recipient', 'sender', 'notification_type', 'priority')
        }),
        ('Content', {
            'fields': ('title', 'message', 'content_type', 'object_id', 'action_url')
        }),
        ('Metadata', {
            'fields': ('metadata',),
            'classes': ('collapse',)
        }),
        ('Delivery Status', {
            'fields': ('is_read', 'read_at', 'push_sent', 'email_sent', 'sms_sent', 'in_app_delivered'),
            'classes': ('collapse',)
        }),
        ('Firebase Integration', {
            'fields': ('firebase_message_id', 'firebase_topic'),
            'classes': ('collapse',)
        }),
        ('Timing', {
            'fields': ('scheduled_at', 'expires_at', 'created_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(NotificationTemplate)
class NotificationTemplateAdmin(admin.ModelAdmin):
    list_display = ('notification_type', 'channel', 'is_active', 'priority', 'created_at')
    list_filter = ('notification_type', 'channel', 'is_active', 'priority', 'created_at')
    search_fields = ('notification_type', 'title_template', 'message_template')
    ordering = ('notification_type', 'channel')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(NotificationBatch)
class NotificationBatchAdmin(admin.ModelAdmin):
    list_display = ('batch_type', 'title', 'scheduled_at', 'is_sent', 'total_sent', 'total_failed', 'created_at')
    list_filter = ('batch_type', 'is_sent', 'scheduled_at', 'created_at')
    search_fields = ('title', 'message')
    ordering = ('-scheduled_at',)
    readonly_fields = ('id', 'sent_at', 'total_sent', 'total_failed', 'created_at')
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('batch_type', 'title', 'message')
        }),
        ('Scheduling', {
            'fields': ('scheduled_at', 'is_sent', 'sent_at')
        }),
        ('Target Users', {
            'fields': ('target_users', 'target_criteria'),
            'classes': ('collapse',)
        }),
        ('Results', {
            'fields': ('total_sent', 'total_failed'),
            'classes': ('collapse',)
        }),
    )


@admin.register(NotificationAnalytics)
class NotificationAnalyticsAdmin(admin.ModelAdmin):
    list_display = ('date', 'notification_type', 'channel', 'total_sent', 'delivery_rate', 'open_rate', 'click_rate')
    list_filter = ('date', 'notification_type', 'channel')
    search_fields = ('notification_type', 'channel')
    ordering = ('-date',)
    readonly_fields = ('created_at',)
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('date', 'notification_type', 'channel')
        }),
        ('Counts', {
            'fields': ('total_sent', 'total_delivered', 'total_opened', 'total_clicked')
        }),
        ('Rates', {
            'fields': ('delivery_rate', 'open_rate', 'click_rate')
        }),
    )


# =============================================================================
# ADMIN FOR SEPARATE LISTING MODELS
# =============================================================================

@admin.register(HouseRental)
class HouseRentalAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'agent', 'price', 'bedrooms', 'bathrooms', 'status', 'approved', 'created_at')
    list_filter = ('status', 'approved', 'agent', 'furnished', 'parking', 'garden', 'security', 'wifi', 'air_conditioning', 'created_at')
    list_editable = ('approved',)
    search_fields = ('title', 'description', 'address', 'user__username', 'user__email', 'agent__username', 'agent__email')
    readonly_fields = ('views_count', 'likes_count', 'rating', 'reviews_count', 'created_at', 'updated_at')
    fieldsets = (
        ('Basic Information', {
            'fields': ('user', 'title', 'description', 'price', 'currency')
        }),
        ('Agent', {
            'fields': ('agent',)
        }),
        ('Location', {
            'fields': ('address', 'location', 'latitude', 'longitude')
        }),
        ('Contact', {
            'fields': ('contact_phone', 'contact_email', 'contact_name')
        }),
        ('House Details', {
            'fields': ('bedrooms', 'bathrooms', 'area', 'furnished', 'parking', 'garden', 'security', 'wifi', 'air_conditioning', 'water', 'electricity', 'durawall', 'ceiling', 'painted', 'tiled')
        }),
        ('Media', {
            'fields': ('featured_image', 'images')
        }),
        ('Status & Engagement', {
            'fields': ('status', 'approved', 'views_count', 'likes_count', 'rating', 'reviews_count')
        }),
        ('Dates', {
            'fields': ('created_at', 'updated_at', 'expires_at')
        }),
    )


@admin.register(Auction)
class AuctionAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'agent', 'starting_price', 'current_bid', 'status', 'approved', 'end_time', 'created_at')
    list_filter = ('status', 'approved', 'condition', 'category', 'agent', 'created_at')
    list_editable = ('approved',)
    search_fields = ('title', 'description', 'user__username', 'user__email', 'agent__username', 'agent__email')
    readonly_fields = ('start_time', 'views_count', 'likes_count', 'bids_count', 'created_at', 'updated_at')
    fieldsets = (
        ('Basic Information', {
            'fields': ('user', 'title', 'description', 'starting_price', 'current_bid', 'currency')
        }),
        ('Location', {
            'fields': ('address', 'location', 'latitude', 'longitude')
        }),
        ('Contact', {
            'fields': ('contact_phone', 'contact_email', 'contact_name')
        }),
        ('Auction Details', {
            'fields': ('category', 'condition', 'start_time', 'end_time')
        }),
        ('Agent', {
            'fields': ('agent',)
        }),
        ('Media', {
            'fields': ('featured_image', 'images')
        }),
        ('Status & Engagement', {
            'fields': ('status', 'approved', 'views_count', 'likes_count', 'bids_count')
        }),
        ('Dates', {
            'fields': ('created_at', 'updated_at')
        }),
    )


@admin.register(VehicleHire)
class VehicleHireAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'make', 'model', 'year', 'price_per_day', 'status', 'approved', 'created_at')
    list_filter = ('status', 'approved', 'vehicle_type', 'fuel_type', 'transmission', 'created_at')
    list_editable = ('approved',)
    search_fields = ('title', 'description', 'make', 'model', 'user__username', 'user__email')
    readonly_fields = ('views_count', 'likes_count', 'rating', 'reviews_count', 'created_at', 'updated_at')
    fieldsets = (
        ('Basic Information', {
            'fields': ('user', 'title', 'description', 'price_per_day', 'currency')
        }),
        ('Location', {
            'fields': ('address', 'location', 'latitude', 'longitude')
        }),
        ('Contact', {
            'fields': ('contact_phone', 'contact_email', 'contact_name')
        }),
        ('Vehicle Details', {
            'fields': ('make', 'model', 'year', 'vehicle_type', 'fuel_type', 'transmission', 'seats')
        }),
        ('Media', {
            'fields': ('featured_image', 'images')
        }),
        ('Status & Engagement', {
            'fields': ('status', 'approved', 'views_count', 'likes_count', 'rating', 'reviews_count')
        }),
        ('Dates', {
            'fields': ('created_at', 'updated_at')
        }),
    )


@admin.register(Institution)
class InstitutionAdmin(admin.ModelAdmin):
    list_display = ('name', 'user', 'institution_type', 'status', 'approved', 'created_at')
    list_filter = ('status', 'approved', 'institution_type', 'created_at')
    list_editable = ('approved',)
    search_fields = ('name', 'description', 'user__username', 'user__email', 'accreditation')
    readonly_fields = ('views_count', 'likes_count', 'rating', 'reviews_count', 'created_at', 'updated_at')
    fieldsets = (
        ('Basic Information', {
            'fields': ('user', 'name', 'description', 'institution_type')
        }),
        ('Location', {
            'fields': ('address', 'location', 'latitude', 'longitude')
        }),
        ('Contact', {
            'fields': ('contact_phone', 'contact_email', 'website')
        }),
        ('Institution Details', {
            'fields': ('established_year', 'accreditation', 'services', 'facilities')
        }),
        ('Media', {
            'fields': ('featured_image', 'images')
        }),
        ('Status & Engagement', {
            'fields': ('status', 'approved', 'views_count', 'likes_count', 'rating', 'reviews_count')
        }),
        ('Dates', {
            'fields': ('created_at', 'updated_at')
        }),
    )


@admin.register(SportsEvent)
class SportsEventAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'sport_type', 'event_type', 'start_date', 'status', 'created_at')
    list_filter = ('status', 'sport_type', 'event_type', 'skill_level', 'created_at')
    search_fields = ('title', 'description', 'sport_type', 'venue', 'user__username', 'user__email')
    readonly_fields = ('views_count', 'likes_count', 'participants_count', 'created_at', 'updated_at')
    fieldsets = (
        ('Basic Information', {
            'fields': ('user', 'title', 'description', 'sport_type')
        }),
        ('Location', {
            'fields': ('venue', 'address', 'location', 'latitude', 'longitude')
        }),
        ('Contact', {
            'fields': ('contact_phone', 'contact_email', 'contact_name')
        }),
        ('Event Details', {
            'fields': ('event_type', 'skill_level', 'max_participants', 'registration_fee', 'currency')
        }),
        ('Timing', {
            'fields': ('start_date', 'end_date', 'registration_deadline')
        }),
        ('Media', {
            'fields': ('featured_image', 'images')
        }),
        ('Status & Engagement', {
            'fields': ('status', 'views_count', 'likes_count', 'participants_count')
        }),
        ('Dates', {
            'fields': ('created_at', 'updated_at')
        }),
    )


@admin.register(PaymentConfig)
class PaymentConfigAdmin(admin.ModelAdmin):
    list_display = ('service_type', 'amount', 'currency', 'daily_price_per_day', 'is_active', 'created_at')
    list_filter = ('service_type', 'is_active', 'created_at')
    search_fields = ('service_type', 'description')
    ordering = ('service_type',)
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        ('Service Information', {
            'fields': ('service_type', 'description', 'is_active')
        }),
        ('Payment Details', {
            'fields': ('payment_url', 'amount', 'currency', 'daily_price_per_day')
        }),
        ('Dates', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    # Explicitly set list_display_links to avoid UUID issues
    list_display_links = ('id', 'title')
    list_display = ('id', 'title', 'user', 'company', 'job_type', 'experience_level', 'salary', 'status', 'available', 'approved', 'created_at')
    list_filter = ('status', 'available', 'approved', 'job_type', 'experience_level', 'created_at')
    list_editable = ('approved',)
    search_fields = ('title', 'description', 'requirements', 'company', 'user__username', 'user__email')
    readonly_fields = ('views_count', 'likes_count', 'rating', 'reviews_count', 'created_at', 'updated_at')
    fieldsets = (
        ('Basic Information', {
            'fields': ('user', 'title', 'description', 'requirements', 'company')
        }),
        ('Job Details', {
            'fields': ('job_type', 'experience_level', 'job_icon', 'job_category_id', 'features')
        }),
        ('Compensation', {
            'fields': ('salary', 'currency')
        }),
        ('Location', {
            'fields': ('address', 'location', 'latitude', 'longitude')
        }),
        ('Contact', {
            'fields': ('contact_phone', 'contact_email', 'contact_name')
        }),
        ('Agent', {
            'fields': ('agent',)
        }),
        ('Media', {
            'fields': ('featured_image', 'images')
        }),
        ('Status & Engagement', {
            'fields': ('status', 'available', 'approved', 'views_count', 'likes_count', 'rating', 'reviews_count')
        }),
        ('Dates', {
            'fields': ('created_at', 'updated_at', 'expires_at')
        }),
    )


@admin.register(AgentApplication)
class AgentApplicationAdmin(admin.ModelAdmin):
    list_display = ('user', 'status', 'payment_amount', 'payment_currency', 'application_date', 'reviewed_at')
    list_filter = ('status', 'service_type', 'application_date', 'reviewed_at')
    search_fields = ('user__username', 'user__email', 'payment_reference')
    ordering = ('-application_date',)
    readonly_fields = ('application_date',)
    fieldsets = (
        ('Application Information', {
            'fields': ('user', 'service_type', 'status')
        }),
        ('Payment Information', {
            'fields': ('payment_config', 'payment_reference', 'payment_amount', 'payment_currency')
        }),
        ('Review Information', {
            'fields': ('reviewed_at', 'reviewed_by', 'rejection_reason', 'notes')
        }),
        ('Dates', {
            'fields': ('application_date',),
            'classes': ('collapse',)
        }),
    )


@admin.register(ExploreItem)
class ExploreItemAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'item_type', 'category', 'price', 'status', 'approved', 'is_reported_display', 'created_at')
    list_filter = ('status', 'approved', 'item_type', 'condition', 'created_at')
    list_editable = ('approved',)
    search_fields = ('title', 'description', 'category', 'user__username', 'user__email')
    readonly_fields = ('views_count', 'likes_count', 'offers_count', 'comments_count', 'created_at', 'updated_at')
    
    def is_reported_display(self, obj):
        """Display if explore item is reported"""
        from api.models import UserInteraction
        reported = UserInteraction.objects.filter(
            interaction_type='report',
            content_type='explore_item',
            object_id=str(obj.id)
        ).exists()
        return '⚠️ Reported' if reported else '-'
    is_reported_display.short_description = 'Reported'
    fieldsets = (
        ('Basic Information', {
            'fields': ('user', 'title', 'description', 'price', 'currency')
        }),
        ('Location', {
            'fields': ('address', 'location', 'latitude', 'longitude')
        }),
        ('Contact', {
            'fields': ('contact_phone', 'contact_email', 'contact_name')
        }),
        ('Item Details', {
            'fields': ('item_type', 'category', 'condition')
        }),
        ('Media', {
            'fields': ('featured_image', 'images')
        }),
        ('Status & Engagement', {
            'fields': ('status', 'approved', 'views_count', 'likes_count', 'offers_count', 'comments_count')
        }),
        ('Dates', {
            'fields': ('created_at', 'updated_at', 'expires_at')
        }),
    )
