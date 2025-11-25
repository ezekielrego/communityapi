from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import (
    TokenObtainPairView, TokenRefreshView
)
from rest_framework.authtoken.views import obtain_auth_token
from django.urls import path
from .views import (
    UserViewSet, LocationViewSet, CommunityStatsViewSet, PhoneOTPViewSet, EmailOTPViewSet, BankAccountViewSet,
    CategoryViewSet, ListingViewSet, EventViewSet, EventRegistrationViewSet, BlogPostViewSet, CommentViewSet,
    DiscussionViewSet, AdvertisementViewSet, DeliveryRequestViewSet, DonationViewSet, DonationContributionViewSet,
    MessageViewSet, NotificationViewSet, AuditLogViewSet, GenerateAPITokenView, SuperuserTokenAuthView, PublicApiKeyView,
    send_phone_otp, verify_phone_otp, send_email_otp, verify_email_otp, register_user, create_guest_user, login_user,
    google_oauth_login, google_oauth_callback, google_oauth_success,
    JobsViewSet, VehicleHireViewSet, HouseRentViewSet, AuctionsViewSet, BusinessesViewSet, SportsEventsViewSet,
    register_email, verify_email_link, user_organization, user_verification_status, update_verified_badge,
    BlogCategoryViewSet, BusinessCategoryViewSet, JobCategoryViewSet, PropertyCategoryViewSet, AuctionCategoryViewSet,
    SportsCategoryViewSet, PostCategoryViewSet, EventCategoryViewSet, ListingCategoryViewSet, VehicleCategoryViewSet,
    upload_image, upload_image_base64,
    UserInteractionViewSet, NotificationPreferenceViewSet, EnhancedNotificationViewSet,
    NotificationTemplateViewSet, NotificationBatchViewSet, NotificationAnalyticsViewSet,
    create_notification, create_bulk_notifications, track_interaction,
    HouseRentalViewSet, AuctionViewSet,     VehicleHireViewSet, JobViewSet, InstitutionViewSet, SportsEventViewSet, ExploreItemViewSet,
    PaymentConfigViewSet, AgentApplicationViewSet, certified_agents_list, search
)

router = DefaultRouter()
router.register(r'users', UserViewSet)
router.register(r'locations', LocationViewSet)
router.register(r'community-stats', CommunityStatsViewSet)
router.register(r'phone-otps', PhoneOTPViewSet)
router.register(r'email-otps', EmailOTPViewSet)
router.register(r'bank-accounts', BankAccountViewSet)
router.register(r'categories', CategoryViewSet)
router.register(r'blog-categories', BlogCategoryViewSet)
router.register(r'business-categories', BusinessCategoryViewSet)
router.register(r'job-categories', JobCategoryViewSet)
router.register(r'property-categories', PropertyCategoryViewSet)
router.register(r'auction-categories', AuctionCategoryViewSet)
router.register(r'sports-categories', SportsCategoryViewSet)
router.register(r'post-categories', PostCategoryViewSet)
router.register(r'event-categories', EventCategoryViewSet)
router.register(r'listing-categories', ListingCategoryViewSet)
router.register(r'vehicle-categories', VehicleCategoryViewSet)
router.register(r'listings', ListingViewSet)
router.register(r'listings-jobs', JobsViewSet, basename='listings-jobs')
router.register(r'listings-vehicle-hire', VehicleHireViewSet, basename='listings-vehicle-hire')
router.register(r'listings-house-rent', HouseRentViewSet, basename='listings-house-rent')
router.register(r'listings-auctions', AuctionsViewSet, basename='listings-auctions')
router.register(r'listings-businesses', BusinessesViewSet, basename='listings-businesses')
router.register(r'events', EventViewSet)
router.register(r'events-sports', SportsEventsViewSet, basename='events-sports')
router.register(r'event-registrations', EventRegistrationViewSet)
router.register(r'blog-posts', BlogPostViewSet)
router.register(r'comments', CommentViewSet)
router.register(r'discussions', DiscussionViewSet)
router.register(r'advertisements', AdvertisementViewSet)
router.register(r'delivery-requests', DeliveryRequestViewSet)
router.register(r'donations', DonationViewSet)
router.register(r'donation-contributions', DonationContributionViewSet)
router.register(r'messages', MessageViewSet)
router.register(r'notifications', NotificationViewSet)
router.register(r'audit-logs', AuditLogViewSet)

# Enhanced Notification System
router.register(r'user-interactions', UserInteractionViewSet)
router.register(r'notification-preferences', NotificationPreferenceViewSet)
router.register(r'enhanced-notifications', EnhancedNotificationViewSet)
router.register(r'notification-templates', NotificationTemplateViewSet)
router.register(r'notification-batches', NotificationBatchViewSet)
router.register(r'notification-analytics', NotificationAnalyticsViewSet)

# Separate Listing Models
router.register(r'house-rentals', HouseRentalViewSet)
router.register(r'auctions', AuctionViewSet)
router.register(r'vehicle-hires', VehicleHireViewSet)
router.register(r'jobs', JobViewSet)
router.register(r'institutions', InstitutionViewSet)
router.register(r'sports-events', SportsEventViewSet)
router.register(r'explore-items', ExploreItemViewSet)

# Agent and Payment
router.register(r'payment-configs', PaymentConfigViewSet)
router.register(r'agent-applications', AgentApplicationViewSet)

urlpatterns = [
    # Authentication endpoints
    path('auth/send-phone-otp/', send_phone_otp, name='send_phone_otp'),
    path('auth/verify-phone-otp/', verify_phone_otp, name='verify_phone_otp'),
    path('auth/send-email-otp/', send_email_otp, name='send_email_otp'),
    path('auth/verify-email-otp/', verify_email_otp, name='verify_email_otp'),
    path('auth/register/', register_user, name='register_user'),
    path('auth/register-email/', register_email, name='register_email'),
    path('auth/verify-email/<str:token>/', verify_email_link, name='verify_email_link'),
    path('auth/guest/', create_guest_user, name='create_guest_user'),
    path('auth/login/', login_user, name='login_user'),
    path('auth/google/login/', google_oauth_login, name='google_oauth_login'),
    path('auth/google/callback/', google_oauth_callback, name='google_oauth_callback'),
    path('auth/complete/google-oauth2/', google_oauth_callback, name='google_oauth_complete'),
    path('auth/google/success/', google_oauth_success, name='google_oauth_success'),
    
    # JWT endpoints
    path('token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    
    # API key endpoints
    path('api-token-auth/', SuperuserTokenAuthView.as_view(), name='api_token_auth'),
    path('generate-api', GenerateAPITokenView.as_view(), name='generate_api'),
    path('public-api-key', PublicApiKeyView.as_view(), name='public_api_key'),
    
    # User organization endpoints
    path('user/organization/', user_organization, name='user_organization'),
    
    # User verification endpoints
    path('user/verification-status/', user_verification_status, name='user_verification_status'),
    path('user/update-badge/', update_verified_badge, name='update_verified_badge'),
    
    # Image upload endpoints
    path('upload-image/', upload_image, name='upload_image'),
    path('upload-image-base64/', upload_image_base64, name='upload_image_base64'),
    
    # Enhanced Notification System endpoints
    path('notifications/create/', create_notification, name='create_notification'),
    path('notifications/create-bulk/', create_bulk_notifications, name='create_bulk_notifications'),
    path('notifications/track-interaction/', track_interaction, name='track_interaction'),
    
    # Agent endpoints
    path('agents/certified/', certified_agents_list, name='certified_agents_list'),
    
    # Search endpoint
    path('search/', search, name='search'),
]
urlpatterns += router.urls 