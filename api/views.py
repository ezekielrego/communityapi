from django.shortcuts import render, redirect
from django.conf import settings
from django.core.mail import send_mail
from django.template.loader import render_to_string
from rest_framework import viewsets, status
from rest_framework.decorators import api_view, permission_classes, action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from django.contrib.auth import authenticate
from rest_framework.authtoken.models import Token
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from rest_framework.authtoken.views import ObtainAuthToken
from django.views.generic import TemplateView
from django.http import HttpResponse, JsonResponse
import secrets
import random
import string
from django.utils import timezone
from datetime import timedelta
import requests
import urllib.parse
import json

from .models import (
    User, Location, CommunityStats, PhoneOTP, EmailOTP, BankAccount, 
    Category, Listing, Event, EventRegistration, BlogPost, Comment, 
    Discussion, Advertisement, DeliveryRequest, Donation, DonationContribution,
    Message, Notification, AuditLog, ApiClientKey, EmailVerification,
    BlogCategory, BusinessCategory, JobCategory, PropertyCategory, AuctionCategory,
    SportsCategory, PostCategory, EventCategory, ListingCategory, VehicleCategory,
    UserInteraction, NotificationPreference, EnhancedNotification, 
    NotificationTemplate, NotificationBatch, NotificationAnalytics,
    HouseRental, Auction, VehicleHire, Job, Institution, SportsEvent, ExploreItem,
    PaymentConfig, AgentApplication
)
from .serializers import (
    UserSerializer, LocationSerializer, CommunityStatsSerializer, PhoneOTPSerializer, EmailOTPSerializer, BankAccountSerializer,
    CategorySerializer, ListingSerializer, EventSerializer, EventRegistrationSerializer, BlogPostSerializer, CommentSerializer,
    DiscussionSerializer, AdvertisementSerializer, DeliveryRequestSerializer, DonationSerializer, DonationContributionSerializer,
    MessageSerializer, NotificationSerializer, AuditLogSerializer, ApiClientKeySerializer,
    BlogCategorySerializer, BusinessCategorySerializer, JobCategorySerializer, PropertyCategorySerializer,
    AuctionCategorySerializer, SportsCategorySerializer, PostCategorySerializer, EventCategorySerializer,
    ListingCategorySerializer, VehicleCategorySerializer,
    SimpleUserSerializer, SimpleListingSerializer, SimpleEventSerializer, SimpleBlogPostSerializer, SimpleMessageSerializer,
    UserInteractionSerializer, NotificationPreferenceSerializer, EnhancedNotificationSerializer,
    NotificationTemplateSerializer, NotificationBatchSerializer, NotificationAnalyticsSerializer,
    CreateNotificationSerializer, BulkNotificationSerializer, NotificationStatsSerializer,
    HouseRentalSerializer, AuctionSerializer, VehicleHireSerializer, JobSerializer, InstitutionSerializer, SportsEventSerializer, ExploreItemSerializer,
    PaymentConfigSerializer, AgentApplicationSerializer, CertifiedAgentSerializer
)
from django.views.generic import TemplateView
from django.contrib.auth import authenticate
from rest_framework.authtoken.models import Token
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from rest_framework.authtoken.views import ObtainAuthToken
from rest_framework.views import APIView
from rest_framework.permissions import BasePermission
from django.http import HttpResponse
import base64
import uuid
from .error_handlers import (
    error_response, success_response, handle_exception, 
    validate_required_fields, validate_phone, validate_email,
    ERROR_MESSAGES, APIError
)
from .error_handlers import (
    error_response, success_response, handle_exception, 
    validate_required_fields, validate_phone, validate_email,
    ERROR_MESSAGES, APIError
)

# Create your views here.

# Permission that allows either DRF auth OR X-API-KEY
class HasApiKeyOrAuthenticated(BasePermission):
    def has_permission(self, request, view):
        api_key = request.headers.get('X-API-KEY') or request.query_params.get('api_key')
        if api_key and ApiClientKey.objects.filter(key=api_key).exists():
            return True
        return bool(request.user and request.user.is_authenticated)

# Community App ViewSets
class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [HasApiKeyOrAuthenticated]
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def me(self, request):
        """Get current authenticated user"""
        serializer = self.get_serializer(request.user)
        return Response(serializer.data)

class LocationViewSet(viewsets.ModelViewSet):
    queryset = Location.objects.all()
    serializer_class = LocationSerializer
    permission_classes = [HasApiKeyOrAuthenticated]

class CommunityStatsViewSet(viewsets.ModelViewSet):
    queryset = CommunityStats.objects.all()
    serializer_class = CommunityStatsSerializer
    permission_classes = [HasApiKeyOrAuthenticated]

class PhoneOTPViewSet(viewsets.ModelViewSet):
    queryset = PhoneOTP.objects.all()
    serializer_class = PhoneOTPSerializer
    permission_classes = [HasApiKeyOrAuthenticated]

class EmailOTPViewSet(viewsets.ModelViewSet):
    queryset = EmailOTP.objects.all()
    serializer_class = EmailOTPSerializer
    permission_classes = [HasApiKeyOrAuthenticated]

class BankAccountViewSet(viewsets.ModelViewSet):
    queryset = BankAccount.objects.all()
    serializer_class = BankAccountSerializer
    permission_classes = [HasApiKeyOrAuthenticated]

class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.filter(is_active=True)
    serializer_class = CategorySerializer
    permission_classes = [HasApiKeyOrAuthenticated]

class BlogCategoryViewSet(viewsets.ModelViewSet):
    queryset = BlogCategory.objects.filter(is_active=True)
    serializer_class = BlogCategorySerializer
    permission_classes = [HasApiKeyOrAuthenticated]

class BusinessCategoryViewSet(viewsets.ModelViewSet):
    queryset = BusinessCategory.objects.filter(is_active=True)
    serializer_class = BusinessCategorySerializer
    permission_classes = [HasApiKeyOrAuthenticated]

class JobCategoryViewSet(viewsets.ModelViewSet):
    queryset = JobCategory.objects.filter(is_active=True)
    serializer_class = JobCategorySerializer
    permission_classes = [HasApiKeyOrAuthenticated]

class PropertyCategoryViewSet(viewsets.ModelViewSet):
    queryset = PropertyCategory.objects.filter(is_active=True)
    serializer_class = PropertyCategorySerializer
    permission_classes = [HasApiKeyOrAuthenticated]

class AuctionCategoryViewSet(viewsets.ModelViewSet):
    queryset = AuctionCategory.objects.filter(is_active=True)
    serializer_class = AuctionCategorySerializer
    permission_classes = [HasApiKeyOrAuthenticated]

class SportsCategoryViewSet(viewsets.ModelViewSet):
    queryset = SportsCategory.objects.filter(is_active=True)
    serializer_class = SportsCategorySerializer
    permission_classes = [HasApiKeyOrAuthenticated]

class PostCategoryViewSet(viewsets.ModelViewSet):
    queryset = PostCategory.objects.filter(is_active=True)
    serializer_class = PostCategorySerializer
    permission_classes = [HasApiKeyOrAuthenticated]

class EventCategoryViewSet(viewsets.ModelViewSet):
    queryset = EventCategory.objects.filter(is_active=True)
    serializer_class = EventCategorySerializer
    permission_classes = [HasApiKeyOrAuthenticated]

class ListingCategoryViewSet(viewsets.ModelViewSet):
    queryset = ListingCategory.objects.filter(is_active=True)
    serializer_class = ListingCategorySerializer
    permission_classes = [HasApiKeyOrAuthenticated]

class VehicleCategoryViewSet(viewsets.ModelViewSet):
    queryset = VehicleCategory.objects.all()
    serializer_class = VehicleCategorySerializer
    permission_classes = [HasApiKeyOrAuthenticated]

class ListingViewSet(viewsets.ModelViewSet):
    queryset = Listing.objects.filter(status='active', approved=True)
    serializer_class = ListingSerializer
    permission_classes = [HasApiKeyOrAuthenticated]

    def get_queryset(self):
        """
        For list view, only show approved listings.
        For detail/update/delete, allow users to see their own unapproved listings.
        For create, allow all (no filtering).
        """
        if self.action == 'list':
            # Check if user_id query param is provided (for MyPosts screen)
            user_id = self.request.query_params.get('user_id')
            if user_id and self.request.user.is_authenticated and str(self.request.user.id) == str(user_id):
                # User viewing their own posts - show all (approved and unapproved)
                return Listing.objects.filter(status='active', user_id=user_id)
            return Listing.objects.filter(status='active', approved=True)
        elif self.action in ['retrieve', 'update', 'partial_update', 'destroy']:
            # Allow users to see their own listings even if not approved
            queryset = Listing.objects.filter(status='active')
            user = self.request.user
            if user and user.is_authenticated:
                # Show approved listings OR user's own listings
                from django.db.models import Q
                queryset = queryset.filter(Q(approved=True) | Q(user=user))
            else:
                queryset = queryset.filter(approved=True)
            return queryset
        # For create action, return all (no filtering needed)
        return Listing.objects.all()

    @action(detail=False, methods=['get'])
    def featured(self, request):
        featured_listings = self.queryset.filter(is_featured=True)
        serializer = SimpleListingSerializer(featured_listings, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def reported(self, request):
        """Get all reported listings (admin only)"""
        if not request.user.is_authenticated or not request.user.is_staff:
            return Response({'error': 'Admin access required'}, status=status.HTTP_403_FORBIDDEN)
        
        # Get listings that have is_reported in attributes
        from django.db.models import Q
        reported_listings = Listing.objects.filter(
            Q(attributes__is_reported=True) | Q(attributes__has_key='is_reported')
        ).filter(attributes__is_reported=True)
        
        serializer = ListingSerializer(reported_listings, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def home_feed(self, request):
        """
        Get listings for home feed with smart trending + sponsored logic.
        Returns: All sponsored + top 10% of trending (randomized if > 50 items)
        """
        listing_type = request.query_params.get('listing_type')
        queryset = self.queryset
        
        # Filter by listing type if specified
        if listing_type:
            queryset = queryset.filter(listing_type=listing_type)
        
        # Get home feed items
        feed_items = get_home_feed_items(
            queryset,
            engagement_fields=['views_count', 'likes_count'],
            limit=None  # No limit, return all
        )
        
        serializer = SimpleListingSerializer(feed_items, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def by_category(self, request):
        category_id = request.query_params.get('category_id')
        if category_id:
            listings = self.queryset.filter(category_id=category_id)
            serializer = SimpleListingSerializer(listings, many=True)
            return Response(serializer.data)
        return Response({'error': 'category_id parameter required'}, status=400)

    @action(detail=True, methods=['post'])
    def like(self, request, pk=None):
        listing = self.get_object()
        user_id = request.data.get('user_id')
        
        if not user_id:
            return Response({'error': 'User ID is required'}, status=400)
        
        # Check if user already liked
        liked_by = listing.attributes.get('liked_by', [])
        if str(user_id) in liked_by:
            return Response({'error': 'You have already liked this business'}, status=400)
        
        # Add user to liked_by list
        liked_by.append(str(user_id))
        listing.attributes['liked_by'] = liked_by
        listing.likes_count += 1
        listing.save()
        
        return Response({'likes_count': listing.likes_count})

    @action(detail=True, methods=['post'])
    def view(self, request, pk=None):
        listing = self.get_object()
        listing.views_count += 1
        listing.save()
        return Response({'views_count': listing.views_count})

    @action(detail=True, methods=['post'])
    def rate(self, request, pk=None):
        listing = self.get_object()
        rating = request.data.get('rating')
        user_id = request.data.get('user_id')
        
        print(f"Rating request for listing {pk}: rating={rating}, user_id={user_id}")
        
        if not user_id:
            return Response({'error': 'User ID is required'}, status=400)
            
        if not rating or rating < 1 or rating > 5:
            return Response({'error': 'Invalid rating. Must be between 1 and 5'}, status=400)
        
        # Check if user already rated
        rated_by = listing.rated_by or []
        if str(user_id) in rated_by:
            return Response({'error': 'You have already rated this business'}, status=400)
        
        # Add user to rated_by list
        rated_by.append(str(user_id))
        
        # Proper average rating calculation
        current_reviews = listing.reviews_count or 0
        current_rating = listing.rating or 0
        
        # Calculate new average
        total_rating = (current_rating * current_reviews) + rating
        new_reviews_count = current_reviews + 1
        new_average_rating = total_rating / new_reviews_count
        
        # Update the listing
        listing.rating = round(new_average_rating, 1)
        listing.reviews_count = new_reviews_count
        listing.rated_by = rated_by
        listing.save()
        
        print(f"Updated listing: rating={listing.rating}, reviews_count={listing.reviews_count}, rated_by={listing.rated_by}")
        
        return Response({
            'rating': float(listing.rating), 
            'reviews_count': listing.reviews_count,
            'message': 'Rating submitted successfully'
        })

    @action(detail=True, methods=['post'])
    def report(self, request, pk=None):
        """Report a listing for admin review"""
        listing = self.get_object()
        user_id = request.data.get('user_id')
        reason = request.data.get('reason', 'User reported listing')
        
        if not user_id:
            return Response({'error': 'User ID is required'}, status=400)
        
        # Store report in attributes
        reported_by = listing.attributes.get('reported_by', [])
        if str(user_id) not in reported_by:
            reported_by.append(str(user_id))
            listing.attributes['reported_by'] = reported_by
            listing.attributes['is_reported'] = True
            listing.save()
            
            # Create UserInteraction record
            from api.models import UserInteraction
            try:
                from api.models import User
                user = User.objects.get(id=user_id)
                UserInteraction.objects.create(
                    user=user,
                    interaction_type='report',
                    content_type='listing',
                    object_id=str(listing.id),
                    metadata={'reason': reason}
                )
            except Exception as e:
                print(f"Error creating UserInteraction for report: {e}")
                pass
        
        return Response({
            'message': 'Listing has been reported. Administrators will review it.',
            'is_reported': True
        })

class JobsViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Listing.objects.filter(status='active', listing_type='job', approved=True)
    serializer_class = SimpleListingSerializer
    permission_classes = [HasApiKeyOrAuthenticated]

class VehicleHireViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Listing.objects.filter(status='active', listing_type='vehicle_hire', approved=True)
    serializer_class = SimpleListingSerializer
    permission_classes = [HasApiKeyOrAuthenticated]

class HouseRentViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Listing.objects.filter(status='active', listing_type='house_rent', approved=True)
    serializer_class = SimpleListingSerializer
    permission_classes = [HasApiKeyOrAuthenticated]

class AuctionsViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Listing.objects.filter(status='active', listing_type='auction', approved=True)
    serializer_class = SimpleListingSerializer
    permission_classes = [HasApiKeyOrAuthenticated]

class BusinessesViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Listing.objects.filter(status='active', listing_type='business', approved=True)
    serializer_class = SimpleListingSerializer
    permission_classes = [HasApiKeyOrAuthenticated]

class SportsEventsViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Event.objects.filter(is_published=True, event_type__in=['sports','soccer','pool','games'])
    serializer_class = SimpleEventSerializer
    permission_classes = [HasApiKeyOrAuthenticated]

class EventViewSet(viewsets.ModelViewSet):
    queryset = Event.objects.filter(is_published=True)
    serializer_class = EventSerializer
    permission_classes = [HasApiKeyOrAuthenticated]

    @action(detail=False, methods=['get'])
    def upcoming(self, request):
        upcoming_events = self.queryset.filter(event_date__gte=timezone.now())
        serializer = SimpleEventSerializer(upcoming_events, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def by_type(self, request):
        event_type = request.query_params.get('event_type')
        if event_type:
            events = self.queryset.filter(event_type=event_type)
            serializer = SimpleEventSerializer(events, many=True)
            return Response(serializer.data)
        return Response({'error': 'event_type parameter required'}, status=400)
    
    @action(detail=False, methods=['get'])
    def reported(self, request):
        """Get all reported events (admin only)"""
        if not request.user.is_authenticated or not request.user.is_staff:
            return Response({'error': 'Admin access required'}, status=status.HTTP_403_FORBIDDEN)
        
        reported_events = Event.objects.filter(is_reported=True)
        serializer = EventSerializer(reported_events, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def home_feed(self, request):
        """Get events for home feed with smart trending + sponsored logic"""
        queryset = Event.objects.filter(is_published=True)
        feed_items = get_home_feed_items(
            queryset,
            engagement_fields=['views_count', 'likes_count', 'attendees_count'],
            limit=None
        )
        serializer = SimpleEventSerializer(feed_items, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def report(self, request, pk=None):
        """Report an event for admin review"""
        event = self.get_object()
        user = request.user
        
        # Mark event as reported
        event.is_reported = True
        event.save()
        
        # Create UserInteraction record
        from api.models import UserInteraction
        UserInteraction.objects.create(
            user=user,
            interaction_type='report',
            content_type='event',
            object_id=event.id,
            metadata={'reason': 'User reported event'}
        )
        
        return Response({
            'message': 'Event has been reported. Administrators will review it.',
            'is_reported': True
        })

class EventRegistrationViewSet(viewsets.ModelViewSet):
    queryset = EventRegistration.objects.all()
    serializer_class = EventRegistrationSerializer
    permission_classes = [HasApiKeyOrAuthenticated]

class BlogPostViewSet(viewsets.ModelViewSet):
    queryset = BlogPost.objects.all()  # Required for router basename
    serializer_class = BlogPostSerializer
    permission_classes = [HasApiKeyOrAuthenticated]

    def get_queryset(self):
        # For GET requests, only show published posts
        # For POST/PUT/PATCH requests, allow all posts (for creation/editing)
        if self.request.method == 'GET':
            return BlogPost.objects.filter(is_published=True)
        return BlogPost.objects.all()

    @action(detail=False, methods=['get'])
    def featured(self, request):
        featured_posts = BlogPost.objects.filter(is_published=True, is_featured=True)
        serializer = SimpleBlogPostSerializer(featured_posts, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def trending(self, request):
        # Update trending scores for all posts first
        BlogPost.update_all_trending_scores()
        
        # Get trending posts ordered by trending score
        trending_posts = BlogPost.get_trending_posts(limit=10)
        
        # If no trending posts, fallback to random published posts
        if not trending_posts.exists():
            trending_posts = BlogPost.objects.filter(
                is_published=True
            ).order_by('?')[:10]  # Random order
        
        serializer = SimpleBlogPostSerializer(trending_posts, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def like(self, request, pk=None):
        blog_post = self.get_object()
        user_id = request.data.get('user_id')
        
        if not user_id:
            return Response({'error': 'user_id is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Check if user already liked
        liked_by = blog_post.attributes.get('liked_by', [])
        if str(user_id) in liked_by:
            return Response({'error': 'You have already liked this blog post'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Add user to liked_by and increment likes_count
        liked_by.append(str(user_id))
        blog_post.attributes['liked_by'] = liked_by
        blog_post.likes_count += 1
        blog_post.save()
        
        # Update trending score when liked
        blog_post.update_activity('like')
        
        return Response({
            'likes_count': blog_post.likes_count,
            'message': 'Blog post liked successfully'
        })

class CommentViewSet(viewsets.ModelViewSet):
    queryset = Comment.objects.filter(is_approved=True)
    serializer_class = CommentSerializer
    permission_classes = [HasApiKeyOrAuthenticated]

    @action(detail=True, methods=['post'])
    def like(self, request, pk=None):
        comment = self.get_object()
        user_id = request.data.get('user_id')
        
        if not user_id:
            return Response({'error': 'user_id is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Check if user already liked
        liked_by = comment.attributes.get('liked_by', [])
        if str(user_id) in liked_by:
            return Response({'error': 'You have already liked this comment'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Add user to liked_by and increment likes_count
        liked_by.append(str(user_id))
        comment.attributes['liked_by'] = liked_by
        comment.likes_count += 1
        comment.save()
        
        return Response({
            'likes_count': comment.likes_count,
            'message': 'Comment liked successfully'
        })

class DiscussionViewSet(viewsets.ModelViewSet):
    queryset = Discussion.objects.all()
    serializer_class = DiscussionSerializer
    permission_classes = [HasApiKeyOrAuthenticated]

class AdvertisementViewSet(viewsets.ModelViewSet):
    queryset = Advertisement.objects.filter(is_active=True)
    serializer_class = AdvertisementSerializer
    permission_classes = [HasApiKeyOrAuthenticated]
    
    def get_queryset(self):
        from django.db.models import Q
        from django.utils import timezone
        from decimal import Decimal
        import random
        
        queryset = Advertisement.objects.filter(is_active=True)
        # Filter by position if provided
        position = self.request.query_params.get('position', None)
        if position:
            queryset = queryset.filter(Q(position=position) | Q(position='both'))
        # Filter by date range (only show ads within their campaign period)
        now = timezone.now()
        queryset = queryset.filter(start_date__lte=now, end_date__gte=now)
        
        # Calculate daily spending and disable ads when budget runs out
        # Get ad pricing from PaymentConfig (default $3/day)
        try:
            ad_config = PaymentConfig.objects.get(service_type='ad_placement', is_active=True)
            daily_price = ad_config.daily_price_per_day or Decimal('3.00')
        except PaymentConfig.DoesNotExist:
            daily_price = Decimal('3.00')  # Default $3/day
        
        # Update spending for each ad
        for ad in queryset:
            if ad.last_spending_update:
                # Calculate days since last update
                days_passed = (now - ad.last_spending_update).days
                if days_passed > 0:
                    # Calculate spending for days passed
                    daily_spending = daily_price * days_passed
                    new_spent = ad.spent_amount + daily_spending
                    
                    # Disable ad if budget is depleted
                    if new_spent >= ad.budget:
                        ad.is_active = False
                        ad.spent_amount = ad.budget  # Cap at budget
                    else:
                        ad.spent_amount = new_spent
                    
                    ad.last_spending_update = now
                    ad.save(update_fields=['spent_amount', 'is_active', 'last_spending_update'])
            else:
                # First time calculating - set initial spending
                ad.last_spending_update = now
                ad.save(update_fields=['last_spending_update'])
        
        # Re-filter to exclude disabled ads
        queryset = queryset.filter(is_active=True)
        
        # Filter by location targeting (dynamic - based on admin/user settings)
        # Get user's location if authenticated
        user_location = None
        if self.request.user.is_authenticated and hasattr(self.request.user, 'location') and self.request.user.location:
            user_location = self.request.user.location
        
        # Filter ads by location targeting:
        # - Ads with no location targeting show to everyone (default ads)
        # - Ads with location targeting only show to users in those locations
        # - If user has no location, show only ads with no location targeting (default ads)
        if user_location:
            # User has location: show ads with no targeting OR ads targeting their location
            queryset = queryset.filter(
                Q(target_locations__isnull=True) | 
                Q(target_locations=user_location)
            ).distinct()
        else:
            # User has no location: show only ads with no location targeting (default ads)
            # This ensures default ads show to everyone
            queryset = queryset.filter(target_locations__isnull=True)
        
        # Filter by category and item type targeting (onboarding preferences)
        if self.request.user.is_authenticated:
            user_preferences = getattr(self.request.user, 'preferences', {})
            if isinstance(user_preferences, str):
                import json
                try:
                    user_preferences = json.loads(user_preferences)
                except:
                    user_preferences = {}
            
            user_categories = user_preferences.get('categories', [])
            user_item_types = user_preferences.get('item_types', [])
            
            # Filter by categories: show ads with no category targeting OR ads targeting user's categories
            # User categories are stored as category names/IDs (strings), need to map to Category model
            if user_categories:
                # Map category names to Category objects
                # Categories in preferences are stored as IDs like 'cosmetics', 'electronics', etc.
                # We need to find Category objects by name
                from .models import Category
                category_objects = Category.objects.filter(name__in=user_categories)
                category_ids = list(category_objects.values_list('id', flat=True))
                
                if category_ids:
                    queryset = queryset.filter(
                        Q(target_categories__isnull=True) | 
                        Q(target_categories__id__in=category_ids)
                    ).distinct()
                else:
                    # No matching categories found, show only ads with no category targeting
                    queryset = queryset.filter(target_categories__isnull=True)
            else:
                # User has no categories: show only ads with no category targeting
                queryset = queryset.filter(target_categories__isnull=True)
            
            # Filter by item types: show ads with no item type targeting OR ads targeting user's item types
            # JSONField filtering needs to be done in Python, not in database query
            ad_list = list(queryset)
            if user_item_types:
                # Filter: show ads with no targeting OR ads targeting user's item types
                ad_list = [ad for ad in ad_list if not ad.target_item_types or any(item_type in ad.target_item_types for item_type in user_item_types)]
            else:
                # User has no item types: show only ads with no item type targeting
                ad_list = [ad for ad in ad_list if not ad.target_item_types]
        else:
            # Not authenticated: show only ads with no targeting
            ad_list = list(queryset)
            ad_list = [ad for ad in ad_list if not ad.target_item_types]
        
        # Randomize order for different devices
        random.shuffle(ad_list)  # Randomize order
        
        return ad_list
    
    @action(detail=True, methods=['post'])
    def track_impression(self, request, pk=None):
        """Track ad impression and unique user, and update spending"""
        from django.utils import timezone
        from decimal import Decimal
        
        # Get ad directly by ID, bypassing queryset filters to allow tracking even if filtered out
        try:
            ad = Advertisement.objects.get(id=pk)
        except Advertisement.DoesNotExist:
            return Response({'status': 'error', 'message': 'Ad not found'}, status=404)
        
        # Always increment impressions (even if ad is inactive, we still want to track)
        ad.impressions += 1
        
        # Always increment impressions
        ad.impressions += 1
        
        # Check if ad is still active and has budget before updating spending
        if not ad.is_active or ad.spent_amount >= ad.budget:
            # Still track the impression, but don't update spending or unique users
            ad.save(update_fields=['impressions'])
            return Response({
                'status': 'success', 
                'impressions': ad.impressions,
                'message': 'Ad is inactive or budget depleted'
            })
        
        # Track unique user if authenticated
        user_id = None
        if request.user.is_authenticated:
            user_id = str(request.user.id)
        else:
            # For anonymous users, use session key or IP as identifier
            # In production, you might want to use a more sophisticated method
            session_key = request.session.session_key
            if session_key:
                user_id = f"anon_{session_key}"
        
        # Track unique user (only count once per user)
        is_new_user = False
        if user_id:
            unique_users = ad.unique_users or []
            if user_id not in unique_users:
                unique_users.append(user_id)
                ad.unique_users = unique_users
                ad.unique_users_count = len(unique_users)
                is_new_user = True
        
        # Update spending calculation
        now = timezone.now()
        if ad.last_spending_update:
            days_passed = (now - ad.last_spending_update).days
            if days_passed > 0:
                # Get daily price from PaymentConfig
                try:
                    ad_config = PaymentConfig.objects.get(service_type='ad_placement', is_active=True)
                    daily_price = ad_config.daily_price_per_day or Decimal('3.00')
                except PaymentConfig.DoesNotExist:
                    daily_price = Decimal('3.00')
                
                daily_spending = daily_price * days_passed
                new_spent = ad.spent_amount + daily_spending
                
                # Disable ad if budget is depleted
                if new_spent >= ad.budget:
                    ad.is_active = False
                    ad.spent_amount = ad.budget
                else:
                    ad.spent_amount = new_spent
                
                ad.last_spending_update = now
        else:
            ad.last_spending_update = now
        
        ad.save(update_fields=['impressions', 'unique_users', 'unique_users_count', 'spent_amount', 'is_active', 'last_spending_update'])
        
        return Response({
            'status': 'success', 
            'impressions': ad.impressions,
            'unique_users_count': ad.unique_users_count,
            'spent_amount': float(ad.spent_amount),
            'budget': float(ad.budget),
            'is_active': ad.is_active
        })
    
    @action(detail=True, methods=['post'])
    def track_click(self, request, pk=None):
        """Track ad click"""
        ad = self.get_object()
        ad.clicks += 1
        ad.save(update_fields=['clicks'])
        return Response({'status': 'success', 'clicks': ad.clicks})

class DeliveryRequestViewSet(viewsets.ModelViewSet):
    queryset = DeliveryRequest.objects.all()
    serializer_class = DeliveryRequestSerializer
    permission_classes = [HasApiKeyOrAuthenticated]

class DonationViewSet(viewsets.ModelViewSet):
    queryset = Donation.objects.filter(is_active=True)
    serializer_class = DonationSerializer
    permission_classes = [HasApiKeyOrAuthenticated]

class DonationContributionViewSet(viewsets.ModelViewSet):
    queryset = DonationContribution.objects.all()
    serializer_class = DonationContributionSerializer
    permission_classes = [HasApiKeyOrAuthenticated]

class MessageViewSet(viewsets.ModelViewSet):
    queryset = Message.objects.all()
    serializer_class = MessageSerializer
    permission_classes = [HasApiKeyOrAuthenticated]

class NotificationViewSet(viewsets.ModelViewSet):
    queryset = Notification.objects.all()
    serializer_class = NotificationSerializer
    permission_classes = [HasApiKeyOrAuthenticated]

class AuditLogViewSet(viewsets.ModelViewSet):
    queryset = AuditLog.objects.all()
    serializer_class = AuditLogSerializer
    permission_classes = [HasApiKeyOrAuthenticated]

# Authentication Views for Community App

@api_view(['POST'])
@permission_classes([AllowAny])
@handle_exception
def send_phone_otp(request):
    """Send OTP to phone number"""
    phone = request.data.get('phone')
    purpose = request.data.get('purpose', 'register')
    
    if not phone:
        return error_response(
            message=ERROR_MESSAGES['REQUIRED_FIELD'],
            error_code='REQUIRED_FIELD',
            field='phone'
        )
    
    # Validate phone format
    is_valid, error_msg = validate_phone(phone)
    if not is_valid:
        return error_response(
            message=error_msg,
            error_code='INVALID_PHONE',
            field='phone'
        )
    
    # Generate 6-digit OTP
    otp_code = ''.join(random.choices(string.digits, k=6))
    
    # Create or update OTP record
    otp, created = PhoneOTP.objects.update_or_create(
        phone=phone,
        purpose=purpose,
        defaults={
            'otp_code': otp_code,
            'is_verified': False,
            'attempts': 0
        }
    )
    
    # TODO: Integrate with SMS service to send actual OTP
    # For now, we'll just return the OTP for testing
    return success_response(
        data={
            'otp': otp_code,  # Remove this in production
            'expires_in': 600  # 10 minutes
        },
        message='OTP sent successfully'
    )


@api_view(['POST'])
@permission_classes([AllowAny])
@handle_exception
def verify_phone_otp(request):
    """Verify phone OTP"""
    phone = request.data.get('phone')
    otp_code = request.data.get('otp_code')
    purpose = request.data.get('purpose', 'register')
    
    # Validate required fields
    is_valid, missing_field = validate_required_fields(
        {'phone': phone, 'otp_code': otp_code},
        ['phone', 'otp_code']
    )
    if not is_valid:
        return error_response(
            message=f"{ERROR_MESSAGES['REQUIRED_FIELD']}: {missing_field}",
            error_code='REQUIRED_FIELD',
            field=missing_field
        )
    
    try:
        otp = PhoneOTP.objects.get(phone=phone, purpose=purpose)
    except PhoneOTP.DoesNotExist:
        return error_response(
            message=ERROR_MESSAGES['OTP_NOT_FOUND'],
            error_code='OTP_NOT_FOUND',
            status_code=status.HTTP_404_NOT_FOUND
        )
    
    if otp.is_expired():
        return error_response(
            message=ERROR_MESSAGES['OTP_EXPIRED'],
            error_code='OTP_EXPIRED'
        )
    
    if otp.otp_code != otp_code:
        otp.attempts += 1
        otp.save()
        return error_response(
            message=ERROR_MESSAGES['OTP_INVALID'],
            error_code='OTP_INVALID',
            field='otp_code'
        )
    
    otp.is_verified = True
    otp.save()
    
    return success_response(
        message='Phone number verified successfully'
    )


@api_view(['POST'])
@permission_classes([AllowAny])
@handle_exception
def send_email_otp(request):
    """Send OTP to email"""
    email = request.data.get('email')
    purpose = request.data.get('purpose', 'register')
    
    if not email:
        return error_response(
            message=ERROR_MESSAGES['REQUIRED_FIELD'],
            error_code='REQUIRED_FIELD',
            field='email'
        )
    
    # Validate email format
    is_valid, error_msg = validate_email(email)
    if not is_valid:
        return error_response(
            message=error_msg,
            error_code='INVALID_EMAIL',
            field='email'
        )
    
    # Generate 6-digit OTP
    otp_code = ''.join(random.choices(string.digits, k=6))
    
    # Create or update OTP record
    otp, created = EmailOTP.objects.update_or_create(
        email=email,
        purpose=purpose,
        defaults={
            'otp_code': otp_code,
            'is_verified': False,
            'attempts': 0
        }
    )
    
    # TODO: Integrate with email service to send actual OTP
    # For now, we'll just return the OTP for testing
    return success_response(
        data={
            'otp': otp_code,  # Remove this in production
            'expires_in': 600  # 10 minutes
        },
        message='OTP sent successfully'
    )


@api_view(['POST'])
@permission_classes([AllowAny])
@handle_exception
def verify_email_otp(request):
    """Verify email OTP"""
    email = request.data.get('email')
    otp_code = request.data.get('otp_code')
    purpose = request.data.get('purpose', 'register')
    
    # Validate required fields
    is_valid, missing_field = validate_required_fields(
        {'email': email, 'otp_code': otp_code},
        ['email', 'otp_code']
    )
    if not is_valid:
        return error_response(
            message=f"{ERROR_MESSAGES['REQUIRED_FIELD']}: {missing_field}",
            error_code='REQUIRED_FIELD',
            field=missing_field
        )
    
    try:
        otp = EmailOTP.objects.get(email=email, purpose=purpose)
    except EmailOTP.DoesNotExist:
        return error_response(
            message=ERROR_MESSAGES['OTP_NOT_FOUND'],
            error_code='OTP_NOT_FOUND',
            status_code=status.HTTP_404_NOT_FOUND
        )
    
    if otp.is_expired():
        return error_response(
            message=ERROR_MESSAGES['OTP_EXPIRED'],
            error_code='OTP_EXPIRED'
        )
    
    if otp.otp_code != otp_code:
        otp.attempts += 1
        otp.save()
        return error_response(
            message=ERROR_MESSAGES['OTP_INVALID'],
            error_code='OTP_INVALID',
            field='otp_code'
        )
    
    otp.is_verified = True
    otp.save()
    
    return success_response(
        message='Email verified successfully'
    )


@api_view(['POST'])
@permission_classes([AllowAny])
@handle_exception
def register_user(request):
    """Register a new user with phone or email verification"""
    phone = request.data.get('phone')
    email = request.data.get('email')
    first_name = request.data.get('first_name', '')
    last_name = request.data.get('last_name', '')
    password = request.data.get('password')
    user_type = request.data.get('user_type', 'registered')
    
    # Validate required fields
    if not password:
        return error_response(
            message=ERROR_MESSAGES['REQUIRED_FIELD'],
            error_code='REQUIRED_FIELD',
            field='password'
        )
    
    if not phone and not email:
        return error_response(
            message='Phone number or email is required',
            error_code='REQUIRED_FIELD',
            field='phone_or_email'
        )
    
    # Check if phone is verified
    phone_verified = False
    if phone:
        try:
            phone_otp = PhoneOTP.objects.get(phone=phone, purpose='register')
            phone_verified = phone_otp.is_verified
        except PhoneOTP.DoesNotExist:
            pass
    
    # Check if email is verified
    email_verified = False
    if email:
        try:
            email_otp = EmailOTP.objects.get(email=email, purpose='register')
            email_verified = email_otp.is_verified
        except EmailOTP.DoesNotExist:
            pass
    
    if not phone_verified and not email_verified:
        return error_response(
            message=ERROR_MESSAGES['VERIFICATION_REQUIRED'],
            error_code='VERIFICATION_REQUIRED'
        )
    
    # Check if user already exists
    username = phone or email
    if User.objects.filter(username=username).exists():
        return error_response(
            message='User with this phone/email already exists',
            error_code='ALREADY_EXISTS',
            status_code=status.HTTP_409_CONFLICT
        )
    
    # Create user
    try:
        user = User.objects.create_user(
            username=username,
            email=email,
            phone=phone,
            first_name=first_name,
            last_name=last_name,
            password=password,
            user_type=user_type,
            is_phone_verified=phone_verified,
            is_email_verified=email_verified,
            is_verified=phone_verified or email_verified
        )
    except Exception as e:
        return error_response(
            message='Failed to create user account',
            error_code='USER_CREATION_FAILED',
            details=str(e) if settings.DEBUG else None
        )
    
    # Generate token
    token, created = Token.objects.get_or_create(user=user)
    
    return success_response(
        data={
            'token': token.key,
            'user': SimpleUserSerializer(user).data
        },
        message='User registered successfully'
    )


@api_view(['POST'])
@permission_classes([AllowAny])
@handle_exception
def create_guest_user(request):
    """Create a guest user with device ID"""
    device_id = request.data.get('device_id')
    
    if not device_id:
        return error_response(
            message=ERROR_MESSAGES['REQUIRED_FIELD'],
            error_code='REQUIRED_FIELD',
            field='device_id'
        )
    
    # Check if guest user already exists
    try:
        user = User.objects.get(device_id=device_id, user_type='guest')
        token, created = Token.objects.get_or_create(user=user)
        return success_response(
            data={
                'token': token.key,
                'user': SimpleUserSerializer(user).data
            },
            message='Guest user found'
        )
    except User.DoesNotExist:
        pass
    
    # Create new guest user
    try:
        user = User.objects.create_user(
            username=f"guest_{device_id}",
            user_type='guest',
            device_id=device_id,
            is_verified=True
        )
    except Exception as e:
        return error_response(
            message='Failed to create guest user',
            error_code='GUEST_USER_CREATION_FAILED',
            details=str(e) if settings.DEBUG else None
        )
    
    token, created = Token.objects.get_or_create(user=user)
    
    return success_response(
        data={
            'token': token.key,
            'user': SimpleUserSerializer(user).data
        },
        message='Guest user created successfully'
    )


@api_view(['POST'])
@permission_classes([AllowAny])
@handle_exception
def login_user(request):
    """Login user with phone/email and password"""
    phone = request.data.get('phone')
    email = request.data.get('email')
    password = request.data.get('password')
    
    # Validate required fields
    if not password:
        return error_response(
            message=ERROR_MESSAGES['REQUIRED_FIELD'],
            error_code='REQUIRED_FIELD',
            field='password'
        )
    
    if not phone and not email:
        return error_response(
            message='Phone number or email is required',
            error_code='REQUIRED_FIELD',
            field='phone_or_email'
        )
    
    username = phone or email
    user = authenticate(username=username, password=password)
    
    if not user:
        return error_response(
            message=ERROR_MESSAGES['INVALID_CREDENTIALS'],
            error_code='INVALID_CREDENTIALS',
            status_code=status.HTTP_401_UNAUTHORIZED
        )
    
    if not user.is_active:
        return error_response(
            message='Account is inactive. Please contact support.',
            error_code='ACCOUNT_INACTIVE',
            status_code=status.HTTP_403_FORBIDDEN
        )
    
    token, created = Token.objects.get_or_create(user=user)
    
    return success_response(
        data={
            'token': token.key,
            'user': SimpleUserSerializer(user).data
        },
        message='Login successful'
    )


class GenerateAPITokenView(TemplateView):
    template_name = 'generate_api.html'

    @method_decorator(csrf_exempt)
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)

    def post(self, request, *args, **kwargs):
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(username=username, password=password)
        key = None
        error = None
        if user:
            if user.is_superuser:
                # generate an API key for public access
                key = secrets.token_urlsafe(32)
                ApiClientKey.objects.create(key=key)
            else:
                error = 'Only superusers can generate an API key.'
        else:
            error = 'Invalid credentials.'
        return render(request, self.template_name, {'api_key': key, 'error': error})

class SuperuserTokenAuthView(ObtainAuthToken):
    def post(self, request, *args, **kwargs):
        serializer = self.serializer_class(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        if user.is_superuser:
            token, created = Token.objects.get_or_create(user=user)
            return Response({'token': token.key})
        return Response({'error': 'Only superusers can obtain an API token.'}, status=403)

class PublicApiKeyView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        # generate a random api key and store
        key = secrets.token_urlsafe(32)
        ApiClientKey.objects.create(key=key)
        return Response({'api_key': key})

    def get(self, request):
        # explain how to use
        return Response({
            'message': 'Use X-API-KEY header or api_key query parameter to access endpoints.',
            'generate': request.build_absolute_uri('/api/public-api-key'),
        })


# Email link registration and verification
@api_view(['POST'])
@permission_classes([AllowAny])
def register_email(request):
    email = request.data.get('email')
    password = request.data.get('password')
    first_name = request.data.get('first_name', '')
    last_name = request.data.get('last_name', '')

    if not email or not password:
        return Response({'error': 'Email and password are required'}, status=400)

    if User.objects.filter(email=email).exists():
        return Response({'error': 'Email already in use'}, status=400)

    user = User.objects.create_user(
        username=email,
        email=email,
        password=password,
        first_name=first_name,
        last_name=last_name,
        is_email_verified=False,
        is_verified=False,
        user_type='registered',
    )

    # Create verification token valid for 24 hours
    token = uuid.uuid4().hex + secrets.token_urlsafe(16)
    verification = EmailVerification.objects.create(
        user=user,
        token=token,
        expires_at=timezone.now() + timedelta(hours=24)
    )

    # Build verification URL
    base_url = request.build_absolute_uri('/')[:-1]
    verify_url = f"{base_url}/api/auth/verify-email/{verification.token}/"

    # Send verification email
    subject = 'Verify your email address'
    html_message = render_to_string('verify_email.html', {
        'user': user,
        'verify_url': verify_url,
        'expires_hours': 24,
    })
    try:
        send_mail(
            subject,
            f"Please verify your email: {verify_url}",
            settings.DEFAULT_FROM_EMAIL,
            [email],
            html_message=html_message,
        )
    except Exception as e:
        # If email fails, still return success but indicate email not sent
        return Response({'message': 'User created. Failed to send verification email at this time.'}, status=201)

    return Response({'message': 'User created. Verification email sent.'}, status=201)


@api_view(['GET'])
@permission_classes([AllowAny])
def verify_email_link(request, token):
    try:
        verification = EmailVerification.objects.get(token=token)
    except EmailVerification.DoesNotExist:
        return HttpResponse('<h3>Invalid verification link.</h3>', status=404)

    if verification.used:
        return HttpResponse('<h3>This verification link has already been used.</h3>')
    if verification.is_expired():
        return HttpResponse('<h3>This verification link has expired. Please request a new one.</h3>')

    user = verification.user
    user.is_email_verified = True
    user.is_verified = True
    user.save()
    verification.used = True
    verification.save()

    return render(request, 'verify_success.html', {'user': user})

@api_view(['POST'])
@permission_classes([AllowAny])
def role_login(request):
    # For now, allow role-login without API key to get it working
    # TODO: Add API key validation back once we confirm the key is in the database
    
    role = request.data.get('role')
    login_id = request.data.get('id')
    password = request.data.get('password')

    if not role or not login_id or not password:
        return Response({'error': 'role, id, and password are required'}, status=400)

    # Find user by role-specific ID
    try:
        if role == 'student':
            user = User.objects.get(student_id=login_id, role='student')
        elif role == 'teacher':
            user = User.objects.get(teacher_id=login_id, role='teacher')
        elif role == 'admin':
            user = User.objects.get(admin_id=login_id, role='admin')
        elif role == 'staff':
            # Staff users are linked through the Staff model
            staff = Staff.objects.get(staff_id=login_id)
            user = staff.user
        elif role == 'parent':
            user = User.objects.get(parent_id=login_id, role='parent')
        else:
            return Response({'error': 'invalid role'}, status=400)
    except (User.DoesNotExist, Staff.DoesNotExist):
        return Response({'error': 'invalid credentials'}, status=401)

    # Authenticate using username/password (password stored on user)
    auth_user = authenticate(username=user.username, password=password)
    if not auth_user:
        return Response({'error': 'invalid credentials'}, status=401)

    token, _ = Token.objects.get_or_create(user=auth_user)
    return Response({
        'token': token.key,
        'user': {
            'id': auth_user.id,
            'username': auth_user.username,
            'role': auth_user.role,
            'name': auth_user.get_full_name(),
        }
    })

@api_view(['GET'])
@permission_classes([HasApiKeyOrAuthenticated])
def generate_report_html(request, result_id):
    """Generate HTML report for a specific result"""
    try:
        result = Result.objects.get(id=result_id)
    except Result.DoesNotExist:
        return Response({'error': 'Result not found'}, status=404)
    
    # Generate verification URL
    verification_url = f"https://morganhigh.edu/verify/{result.id}"
    
    # Create SVG logo as base64
    svg_logo = '''
    <svg width="60" height="60" xmlns="http://www.w3.org/2000/svg">
        <rect width="60" height="60" fill="#1c3a6f" rx="8"/>
        <text x="30" y="35" font-family="Arial, sans-serif" font-size="20" font-weight="bold" text-anchor="middle" fill="white">MHS</text>
    </svg>
    '''
    logo_data_url = f"data:image/svg+xml;base64,{base64.b64encode(svg_logo.encode()).decode()}"
    
    # Generate HTML for the report card
    html = f'''
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>Report Card - {result.student.get_full_name()}</title>
        <style>
            body {{
                font-family: Arial, sans-serif;
                margin: 0;
                padding: 20px;
                background: white;
                color: #333;
            }}
            .report-card {{
                max-width: 800px;
                margin: 0 auto;
                border: 2px solid #1c3a6f;
                border-radius: 10px;
                overflow: hidden;
                position: relative;
            }}
            .watermark {{
                position: absolute;
                top: 50%;
                left: 50%;
                transform: translate(-50%, -50%) rotate(-45deg);
                opacity: 0.2;
                z-index: 1;
                pointer-events: none;
            }}
            .content {{
                position: relative;
                z-index: 2;
                background: white;
            }}
            .header {{
                background: linear-gradient(135deg, #1c3a6f, #2c5aa0);
                color: white;
                padding: 20px;
                text-align: center;
            }}
            .logo-section {{
                display: flex;
                align-items: center;
                justify-content: center;
                margin-bottom: 15px;
            }}
            .logo {{
                width: 60px;
                height: 60px;
                margin-right: 20px;
            }}
            .school-info h1 {{
                margin: 0;
                font-size: 24px;
                font-weight: bold;
            }}
            .school-info p {{
                margin: 5px 0;
                font-size: 12px;
            }}
            .student-info {{
                background: #f8f9fa;
                padding: 20px;
                border-bottom: 2px solid #1c3a6f;
            }}
            .info-grid {{
                display: grid;
                grid-template-columns: 1fr 1fr;
                gap: 15px;
            }}
            .info-item {{
                display: flex;
                justify-content: space-between;
                padding: 8px 0;
                border-bottom: 1px solid #ddd;
            }}
            .info-label {{
                font-weight: bold;
                color: #1c3a6f;
            }}
            .grades-section {{
                padding: 20px;
            }}
            .section-title {{
                background: #1c3a6f;
                color: white;
                padding: 10px;
                margin: -20px -20px 20px -20px;
                font-size: 18px;
                font-weight: bold;
                text-align: center;
            }}
            .grades-table {{
                width: 100%;
                border-collapse: collapse;
                margin-bottom: 20px;
            }}
            .grades-table th,
            .grades-table td {{
                border: 1px solid #ddd;
                padding: 10px;
                text-align: center;
            }}
            .grades-table th {{
                background: #f8f9fa;
                font-weight: bold;
                color: #1c3a6f;
            }}
            .grade {{
                font-weight: bold;
                font-size: 16px;
            }}
            .grade-A {{ color: #28a745; }}
            .grade-B {{ color: #17a2b8; }}
            .grade-C {{ color: #ffc107; }}
            .grade-D {{ color: #fd7e14; }}
            .grade-F {{ color: #dc3545; }}
            .summary {{
                background: #f8f9fa;
                padding: 15px;
                border-radius: 5px;
                margin-top: 20px;
            }}
            .summary-item {{
                display: flex;
                justify-content: space-between;
                margin: 8px 0;
                font-size: 14px;
            }}
            .summary-label {{
                font-weight: bold;
            }}
            .footer {{
                background: #1c3a6f;
                color: white;
                padding: 15px;
                display: flex;
                justify-content: space-between;
                align-items: center;
            }}
            .verification {{
                text-align: center;
            }}
            .verification-link {{
                color: #ffc107;
                text-decoration: none;
                font-weight: bold;
            }}
            .verification-link:hover {{
                text-decoration: underline;
            }}
            .date {{
                font-size: 12px;
            }}
            @media print {{
                body {{ margin: 0; padding: 0; }}
                .report-card {{ border: none; box-shadow: none; }}
            }}
        </style>
    </head>
    <body>
        <div class="report-card">
            <!-- Watermark -->
            <div class="watermark">
                <img src="{logo_data_url}" alt="School Logo Watermark" style="width: 200px; height: 200px;" />
            </div>
            
            <div class="content">
                <div class="header">
                    <div class="logo-section">
                        <img src="{logo_data_url}" class="logo" alt="School Logo" />
                        <div class="school-info">
                            <h1>MORGAN HIGH SCHOOL</h1>
                            <p>123 Education Street, Learning City</p>
                            <p>Tel: +1 (555) 123-4567 | Email: info@morganhigh.edu</p>
                        </div>
                    </div>
                </div>
                
                <div class="student-info">
                    <div class="info-grid">
                        <div class="info-item">
                            <span class="info-label">Student Name:</span>
                            <span>{result.student.get_full_name()}</span>
                        </div>
                        <div class="info-item">
                            <span class="info-label">Student ID:</span>
                            <span>{result.student.student_id}</span>
                        </div>
                        <div class="info-item">
                            <span class="info-label">Class:</span>
                            <span>{result.school_class.name if result.school_class else 'N/A'}</span>
                        </div>
                        <div class="info-item">
                            <span class="info-label">Term:</span>
                            <span>{result.term}</span>
                        </div>
                        <div class="info-item">
                            <span class="info-label">Academic Year:</span>
                            <span>{result.academic_year}</span>
                        </div>
                        <div class="info-item">
                            <span class="info-label">Report ID:</span>
                            <span>{result.id}</span>
                        </div>
                    </div>
                </div>
                
                <div class="grades-section">
                    <div class="section-title">ACADEMIC PERFORMANCE</div>
                    <table class="grades-table">
                        <thead>
                            <tr>
                                <th>Subject</th>
                                <th>CA Score</th>
                                <th>Exam Score</th>
                                <th>Total</th>
                                <th>Grade</th>
                                <th>Position</th>
                            </tr>
                        </thead>
                        <tbody>
    '''
    
    # Add subject grades
    if hasattr(result, 'subject_grades') and result.subject_grades:
        for grade in result.subject_grades:
            total_score = grade.get('ca_score', 0) + grade.get('exam_score', 0)
            grade_letter = grade.get('grade', 'N/A')
            grade_class = f"grade-{grade_letter}" if grade_letter in ['A', 'B', 'C', 'D', 'F'] else ""
            
            html += f'''
                            <tr>
                                <td>{grade.get('subject', 'N/A')}</td>
                                <td>{grade.get('ca_score', 0)}</td>
                                <td>{grade.get('exam_score', 0)}</td>
                                <td>{total_score}</td>
                                <td class="grade {grade_class}">{grade_letter}</td>
                                <td>{grade.get('position', 'N/A')}</td>
                            </tr>
            '''
    else:
        # Fallback if no subject grades
        html += '''
                            <tr>
                                <td colspan="6" style="text-align: center; color: #666;">No grades available</td>
                            </tr>
        '''
    
    # Calculate summary
    total_subjects = len(result.subject_grades) if hasattr(result, 'subject_grades') and result.subject_grades else 0
    total_score = sum(grade.get('ca_score', 0) + grade.get('exam_score', 0) for grade in (result.subject_grades or []))
    average_score = total_score / total_subjects if total_subjects > 0 else 0
    
    html += f'''
                        </tbody>
                    </table>
                    
                    <div class="summary">
                        <div class="summary-item">
                            <span class="summary-label">Total Subjects:</span>
                            <span>{total_subjects}</span>
                        </div>
                        <div class="summary-item">
                            <span class="summary-label">Total Score:</span>
                            <span>{total_score}</span>
                        </div>
                        <div class="summary-item">
                            <span class="summary-label">Average Score:</span>
                            <span>{average_score:.1f}</span>
                        </div>
                        <div class="summary-item">
                            <span class="summary-label">Overall Grade:</span>
                            <span class="grade">{result.overall_grade or 'N/A'}</span>
                        </div>
                        <div class="summary-item">
                            <span class="summary-label">Class Position:</span>
                            <span>{result.class_position or 'N/A'}</span>
                        </div>
                    </div>
                </div>
                
                <div class="footer">
                    <div class="verification">
                        <div style="font-size: 12px; margin-bottom: 5px;">Verify this report online:</div>
                        <a href="{verification_url}" class="verification-link" target="_blank">
                            {verification_url}
                        </a>
                        <div style="font-size: 10px; margin-top: 5px; color: #ccc;">
                            Scan QR code or visit link to verify authenticity
                        </div>
                    </div>
                    <div class="date">
                        Date: {result.date.strftime('%B %d, %Y') if result.date else 'N/A'}
                    </div>
                </div>
            </div>
        </div>
    </body>
    </html>
    '''
    
    return HttpResponse(html, content_type='text/html')


@api_view(['GET', 'PUT'])
@permission_classes([IsAuthenticated])
def user_organization(request):
    """Get or update user's organization/business information"""
    user = request.user
    
    if request.method == 'GET':
        return Response({
            'business_name': user.business_name,
            'business_type': user.business_type,
            'business_license': user.business_license,
            'is_business_verified': user.is_business_verified,
            'is_verified': user.is_verified,
            'show_verified_badge': user.show_verified_badge,
        })
    
    elif request.method == 'PUT':
        business_name = request.data.get('business_name', '')
        business_type = request.data.get('business_type', '')
        business_license = request.data.get('business_license', '')
        
        user.business_name = business_name
        user.business_type = business_type
        user.business_license = business_license
        user.save()
        
        return Response({
            'message': 'Organization information updated successfully',
            'business_name': user.business_name,
            'business_type': user.business_type,
            'business_license': user.business_license,
            'is_business_verified': user.is_business_verified,
            'is_verified': user.is_verified,
            'show_verified_badge': user.show_verified_badge,
        })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def upload_image(request):
    """Upload an image and return the URL"""
    print(f"Upload request received from user: {request.user}")
    print(f"Request method: {request.method}")
    print(f"Request content type: {request.content_type}")
    print(f"Request FILES: {request.FILES}")
    print(f"Request POST: {request.POST}")
    
    if 'image' not in request.FILES:
        print("No image in request.FILES")
        return Response({'error': 'No image provided'}, status=400)
    
    image = request.FILES['image']
    print(f"Image details: name={image.name}, size={image.size}, content_type={image.content_type}")
    
    # Validate image type
    allowed_types = ['image/jpeg', 'image/jpg', 'image/png', 'image/gif', 'image/webp']
    if image.content_type not in allowed_types:
        print(f"Invalid image type: {image.content_type}")
        return Response({'error': f'Invalid image type: {image.content_type}'}, status=400)
    
    # Validate image size (max 10MB)
    if image.size > 10 * 1024 * 1024:
        print(f"Image too large: {image.size} bytes")
        return Response({'error': 'Image too large (max 10MB)'}, status=400)
    
    # Generate unique filename
    import uuid
    import os
    from django.core.files.storage import default_storage
    
    file_extension = os.path.splitext(image.name)[1]
    unique_filename = f"{uuid.uuid4()}{file_extension}"
    print(f"Generated filename: {unique_filename}")
    
    try:
        # Save the image
        file_path = default_storage.save(f'blog_images/{unique_filename}', image)
        print(f"Image saved to: {file_path}")
        
        # Get the URL
        image_url = request.build_absolute_uri(default_storage.url(file_path))
        print(f"Image URL: {image_url}")
        
        return Response({
            'success': True,
            'image_url': image_url,
            'filename': unique_filename
        })
    except Exception as e:
        print(f"Error saving image: {str(e)}")
        return Response({'error': f'Failed to save image: {str(e)}'}, status=500)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def upload_image_base64(request):
    """Upload an image from base64 data and return the URL"""
    print(f"Base64 upload request received from user: {request.user}")
    
    try:
        # Import required modules first
        import base64
        import uuid
        import os
        from django.core.files.storage import default_storage
        from django.core.files.base import ContentFile
        
        image_data = request.data.get('image_data')
        filename = request.data.get('filename', f'image_{uuid.uuid4()}.jpg')
        content_type = request.data.get('content_type', 'image/jpeg')
        
        if not image_data:
            return Response({'error': 'No image data provided'}, status=400)
        
        print(f"Received base64 data, length: {len(image_data)}")
        print(f"Filename: {filename}, Content type: {content_type}")
        
        # Remove data URL prefix if present
        if image_data.startswith('data:'):
            image_data = image_data.split(',')[1]
        
        # Decode base64 data
        try:
            image_bytes = base64.b64decode(image_data)
            print(f"Decoded image size: {len(image_bytes)} bytes")
        except Exception as e:
            print(f"Error decoding base64: {str(e)}")
            return Response({'error': 'Invalid base64 data'}, status=400)
        
        # Validate image size (max 10MB)
        if len(image_bytes) > 10 * 1024 * 1024:
            return Response({'error': 'Image too large (max 10MB)'}, status=400)
        
        # Generate unique filename
        file_extension = os.path.splitext(filename)[1] or '.jpg'
        unique_filename = f"{uuid.uuid4()}{file_extension}"
        print(f"Generated filename: {unique_filename}")
        
        # Save the image
        image_file = ContentFile(image_bytes, name=unique_filename)
        file_path = default_storage.save(f'blog_images/{unique_filename}', image_file)
        print(f"Image saved to: {file_path}")
        
        # Get the URL
        image_url = request.build_absolute_uri(default_storage.url(file_path))
        print(f"Image URL: {image_url}")
        
        return Response({
            'success': True,
            'image_url': image_url,
            'filename': unique_filename
        })
        
    except Exception as e:
        print(f"Error in base64 upload: {str(e)}")
        return Response({'error': f'Failed to upload image: {str(e)}'}, status=500)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_verification_status(request):
    """Get user's verification status for badge display"""
    user = request.user
    
    return Response({
        'is_verified': user.is_verified,
        'is_phone_verified': user.is_phone_verified,
        'is_email_verified': user.is_email_verified,
        'is_business_verified': user.is_business_verified,
        'show_verified_badge': user.show_verified_badge,
        'user_type': user.user_type,
        'verification_badge': {
            'show_badge': user.show_verified_badge,
            'badge_type': 'verified',
            'badge_text': 'VERIFIED'
        }
    })


@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def update_verified_badge(request):
    """Update user's verified badge status"""
    user = request.user
    show_badge = request.data.get('show_verified_badge', False)
    
    user.show_verified_badge = show_badge
    user.save()
    
    return Response({
        'message': 'Verified badge status updated successfully',
        'show_verified_badge': user.show_verified_badge,
    })


# Google OAuth views
@api_view(['GET'])
@permission_classes([AllowAny])
def google_oauth_login(request):
    """Initiate Google OAuth login"""
    redirect_uri = request.GET.get('redirect_uri', settings.SOCIAL_AUTH_GOOGLE_OAUTH2_REDIRECT_URI)
    platform = request.GET.get('platform', 'web')  # Get platform: 'mobile' or 'web'
    
    # Use state parameter to pass platform info (standard OAuth practice)
    # Encode platform in state so we can retrieve it in callback
    import base64
    import json
    state_data = {'platform': platform}
    state = base64.urlsafe_b64encode(json.dumps(state_data).encode()).decode().rstrip('=')
    
    # Google OAuth2 authorization URL
    params = {
        'client_id': settings.GOOGLE_CLIENT_ID,
        'redirect_uri': redirect_uri,  # Use original redirect_uri without platform param
        'response_type': 'code',
        'scope': 'openid email profile',
        'access_type': 'offline',
        'prompt': 'consent',
        'state': state,  # Pass platform via state parameter
    }
    
    auth_url = f"https://accounts.google.com/o/oauth2/v2/auth?{urllib.parse.urlencode(params)}"
    
    return redirect(auth_url)


@api_view(['GET'])
@permission_classes([AllowAny])
def google_oauth_callback(request):
    """Handle Google OAuth callback"""
    code = request.GET.get('code')
    error = request.GET.get('error')
    state = request.GET.get('state', '')
    
    if error:
        return JsonResponse({'error': error}, status=400)
    
    if not code:
        return JsonResponse({'error': 'Authorization code not provided'}, status=400)
    
    try:
        # Extract platform from state parameter
        platform = 'web'  # default
        if state:
            try:
                import base64
                import json
                # Add padding if needed
                state += '=' * (4 - len(state) % 4)
                state_data = json.loads(base64.urlsafe_b64decode(state).decode())
                platform = state_data.get('platform', 'web')
            except Exception as e:
                print(f'Error decoding state: {e}')
                # Fallback to query param if state decoding fails
                platform = request.GET.get('platform', 'web')
        else:
            # Fallback to query param if no state
            platform = request.GET.get('platform', 'web')
        
        # Exchange authorization code for access token
        token_url = 'https://oauth2.googleapis.com/token'
        
        # Build redirect_uri - must match exactly what was sent to Google (without platform param)
        redirect_uri = request.build_absolute_uri().split('?')[0]
        
        token_data = {
            'code': code,
            'client_id': settings.GOOGLE_CLIENT_ID,
            'client_secret': settings.GOOGLE_CLIENT_SECRET,
            'redirect_uri': redirect_uri,
            'grant_type': 'authorization_code',
        }
        
        token_response = requests.post(token_url, data=token_data)
        token_response.raise_for_status()
        token_json = token_response.json()
        access_token = token_json.get('access_token')
        
        if not access_token:
            return JsonResponse({'error': 'Failed to get access token'}, status=400)
        
        # Get user info from Google
        user_info_url = 'https://www.googleapis.com/oauth2/v2/userinfo'
        headers = {'Authorization': f'Bearer {access_token}'}
        user_info_response = requests.get(user_info_url, headers=headers)
        user_info_response.raise_for_status()
        user_info = user_info_response.json()
        
        email = user_info.get('email')
        first_name = user_info.get('given_name', '')
        last_name = user_info.get('family_name', '')
        google_id = user_info.get('id')
        
        if not email:
            return JsonResponse({'error': 'Email not provided by Google'}, status=400)
        
        # Get or create user - handle duplicate emails
        try:
            # Try to get existing user (use first() to handle duplicates)
            user = User.objects.filter(email=email).first()
            created = False
            
            if not user:
                # Create new user if doesn't exist
                user = User.objects.create(
                    username=email,
                    email=email,
                    first_name=first_name,
                    last_name=last_name,
                    is_email_verified=True,  # Mark email as verified for Google OAuth
                    is_verified=True,
                    user_type='registered',
                )
                created = True
            else:
                # Update existing user
                user.is_email_verified = True
                user.is_verified = True
                if not user.first_name:
                    user.first_name = first_name
                if not user.last_name:
                    user.last_name = last_name
                user.save()
        except Exception as e:
            # Fallback: if there are duplicates, use the most recent one
            user = User.objects.filter(email=email).order_by('-date_joined').first()
            if not user:
                return JsonResponse({'error': f'Error handling user: {str(e)}'}, status=500)
            # Update the user
            user.is_email_verified = True
            user.is_verified = True
            if not user.first_name:
                user.first_name = first_name
            if not user.last_name:
                user.last_name = last_name
            user.save()
            created = False
        
        # Create or get token
        token, _ = Token.objects.get_or_create(user=user)
        
        # Return token and user data
        user_data = SimpleUserSerializer(user).data
        
        # For web, redirect with token in URL
        if request.GET.get('format') == 'json':
            return JsonResponse({
                'token': token.key,
                'user': user_data,
                'message': 'Login successful'
            })
        
        # Platform is already extracted from state parameter above (around line 1664-1679)
        # Override platform detection based on User-Agent if it's clearly a mobile browser
        # This handles cases like Expo Go with ADB reverse where localhost is used
        user_agent = request.META.get('HTTP_USER_AGENT', '').lower()
        is_mobile_browser = any(mobile in user_agent for mobile in ['android', 'iphone', 'ipad', 'ipod', 'mobile'])
        
        # If User-Agent indicates mobile but platform is 'web', override it
        # This fixes the issue when testing with Expo Go via ADB reverse
        if is_mobile_browser and platform == 'web':
            platform = 'mobile'
        
        # For web/mobile app, redirect to success page that will handle token
        redirect_url = f"{request.build_absolute_uri('/').rstrip('/')}/auth/google/success/?token={token.key}&platform={platform}"
        return redirect(redirect_url)
        
    except requests.RequestException as e:
        return JsonResponse({'error': f'OAuth error: {str(e)}'}, status=400)
    except Exception as e:
        return JsonResponse({'error': f'Unexpected error: {str(e)}'}, status=500)


@api_view(['GET'])
@permission_classes([AllowAny])
def google_oauth_success(request):
    """Success page for Google OAuth - renders HTML page that redirects back to app"""
    token = request.GET.get('token')
    platform = request.GET.get('platform', 'web')  # Get platform: 'mobile' or 'web'
    
    if token:
        try:
            token_obj = Token.objects.get(key=token)
            user_data = SimpleUserSerializer(token_obj.user).data
            
            # If format=json is requested, return JSON
            if request.GET.get('format') == 'json':
                return JsonResponse({
                    'token': token,
                    'user': user_data,
                    'message': 'Login successful'
                })
            
            # Otherwise, render HTML success page with user data and platform
            import json
            return render(request, 'google_oauth_success.html', {
                'token': token,
                'user': token_obj.user,
                'user_data': json.dumps(user_data),  # Pass serialized user data
                'platform': platform  # Pass platform to template
            })
        except Token.DoesNotExist:
            return JsonResponse({'error': 'Invalid token'}, status=400)
    return JsonResponse({'error': 'Token not provided'}, status=400)


# Enhanced Notification System Views

class UserInteractionViewSet(viewsets.ModelViewSet):
    """ViewSet for user interactions (likes, follows, comments, etc.)"""
    queryset = UserInteraction.objects.all()
    serializer_class = UserInteractionSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return UserInteraction.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class NotificationPreferenceViewSet(viewsets.ModelViewSet):
    """ViewSet for user notification preferences"""
    queryset = NotificationPreference.objects.all()
    serializer_class = NotificationPreferenceSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return NotificationPreference.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class EnhancedNotificationViewSet(viewsets.ModelViewSet):
    """ViewSet for enhanced notifications"""
    queryset = EnhancedNotification.objects.all()
    serializer_class = EnhancedNotificationSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return EnhancedNotification.objects.filter(recipient=self.request.user)
    
    @action(detail=True, methods=['post'])
    def mark_as_read(self, request, pk=None):
        """Mark notification as read"""
        notification = self.get_object()
        notification.mark_as_read()
        return Response({'status': 'notification marked as read'})
    
    @action(detail=False, methods=['post'])
    def mark_all_as_read(self, request):
        """Mark all notifications as read"""
        EnhancedNotification.objects.filter(
            recipient=request.user, 
            is_read=False
        ).update(is_read=True, read_at=timezone.now())
        return Response({'status': 'all notifications marked as read'})
    
    @action(detail=False, methods=['get'])
    def unread_count(self, request):
        """Get count of unread notifications"""
        count = EnhancedNotification.objects.filter(
            recipient=request.user, 
            is_read=False
        ).count()
        return Response({'unread_count': count})
    
    @action(detail=False, methods=['get'])
    def stats(self, request):
        """Get notification statistics for user"""
        notifications = EnhancedNotification.objects.filter(recipient=request.user)
        
        stats = {
            'total_notifications': notifications.count(),
            'unread_notifications': notifications.filter(is_read=False).count(),
            'notifications_by_type': {},
            'notifications_by_priority': {},
            'recent_notifications': EnhancedNotificationSerializer(
                notifications[:10], many=True, context={'request': request}
            ).data
        }
        
        # Count by type
        for notification_type, _ in EnhancedNotification.NOTIFICATION_TYPES:
            count = notifications.filter(notification_type=notification_type).count()
            if count > 0:
                stats['notifications_by_type'][notification_type] = count
        
        # Count by priority
        for priority, _ in EnhancedNotification.PRIORITY_LEVELS:
            count = notifications.filter(priority=priority).count()
            if count > 0:
                stats['notifications_by_priority'][priority] = count
        
        return Response(stats)


class NotificationTemplateViewSet(viewsets.ModelViewSet):
    """ViewSet for notification templates (admin only)"""
    queryset = NotificationTemplate.objects.all()
    serializer_class = NotificationTemplateSerializer
    permission_classes = [IsAuthenticated]


class NotificationBatchViewSet(viewsets.ModelViewSet):
    """ViewSet for batch notifications (admin only)"""
    queryset = NotificationBatch.objects.all()
    serializer_class = NotificationBatchSerializer
    permission_classes = [IsAuthenticated]


class NotificationAnalyticsViewSet(viewsets.ModelViewSet):
    """ViewSet for notification analytics (admin only)"""
    queryset = NotificationAnalytics.objects.all()
    serializer_class = NotificationAnalyticsSerializer
    permission_classes = [IsAuthenticated]


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_notification(request):
    """Create a single notification"""
    serializer = CreateNotificationSerializer(data=request.data)
    if serializer.is_valid():
        try:
            recipient = User.objects.get(id=serializer.validated_data['recipient_id'])
            
            notification = EnhancedNotification.objects.create(
                recipient=recipient,
                sender=request.user,
                notification_type=serializer.validated_data['notification_type'],
                title=serializer.validated_data['title'],
                message=serializer.validated_data['message'],
                priority=serializer.validated_data.get('priority', 'normal'),
                content_type=serializer.validated_data.get('content_type', ''),
                object_id=serializer.validated_data.get('object_id'),
                action_url=serializer.validated_data.get('action_url', ''),
                metadata=serializer.validated_data.get('metadata', {}),
                scheduled_at=serializer.validated_data.get('scheduled_at'),
                expires_at=serializer.validated_data.get('expires_at')
            )
            
            # Send Firebase push notification if configured
            try:
                from api.firebase_service import send_push_notification_for_enhanced_notification
                send_push_notification_for_enhanced_notification(notification)
            except Exception as e:
                print(f"Error sending Firebase notification: {e}")
            
            return Response(EnhancedNotificationSerializer(notification).data, status=status.HTTP_201_CREATED)
        except User.DoesNotExist:
            return Response({'error': 'Recipient not found'}, status=status.HTTP_404_NOT_FOUND)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_bulk_notifications(request):
    """Create multiple notifications at once"""
    serializer = BulkNotificationSerializer(data=request.data)
    if serializer.is_valid():
        try:
            recipient_ids = serializer.validated_data['recipient_ids']
            recipients = User.objects.filter(id__in=recipient_ids)
            
            notifications = []
            for recipient in recipients:
                notification = EnhancedNotification.objects.create(
                    recipient=recipient,
                    sender=request.user,
                    notification_type=serializer.validated_data['notification_type'],
                    title=serializer.validated_data['title'],
                    message=serializer.validated_data['message'],
                    priority=serializer.validated_data.get('priority', 'normal'),
                    content_type=serializer.validated_data.get('content_type', ''),
                    object_id=serializer.validated_data.get('object_id'),
                    action_url=serializer.validated_data.get('action_url', ''),
                    metadata=serializer.validated_data.get('metadata', {}),
                    scheduled_at=serializer.validated_data.get('scheduled_at'),
                    expires_at=serializer.validated_data.get('expires_at')
                )
                notifications.append(notification)
                
                # Send Firebase push notification if configured
                try:
                    from api.firebase_service import send_push_notification_for_enhanced_notification
                    send_push_notification_for_enhanced_notification(notification)
                except Exception as e:
                    print(f"Error sending Firebase notification: {e}")
            
            return Response(
                EnhancedNotificationSerializer(notifications, many=True).data, 
                status=status.HTTP_201_CREATED
            )
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def track_interaction(request):
    """Track user interactions (like, follow, comment, etc.)"""
    interaction_type = request.data.get('interaction_type')
    content_type = request.data.get('content_type')
    object_id = request.data.get('object_id')
    metadata = request.data.get('metadata', {})
    
    if not all([interaction_type, content_type, object_id]):
        return Response({'error': 'Missing required fields'}, status=status.HTTP_400_BAD_REQUEST)
    
    # Check if interaction already exists
    interaction, created = UserInteraction.objects.get_or_create(
        user=request.user,
        interaction_type=interaction_type,
        content_type=content_type,
        object_id=object_id,
        defaults={'metadata': metadata}
    )
    
    if not created:
        # Update metadata if interaction already exists
        interaction.metadata = metadata
        interaction.save()
    
    # Create notification for the interaction (if applicable)
    if interaction_type in ['like', 'follow', 'comment', 'reply']:
        # Get the content owner
        content_owner = None
        if content_type == 'listing':
            try:
                listing = Listing.objects.get(id=object_id)
                content_owner = listing.user
            except Listing.DoesNotExist:
                pass
        elif content_type == 'event':
            try:
                event = Event.objects.get(id=object_id)
                content_owner = event.organizer
            except Event.DoesNotExist:
                pass
        elif content_type == 'blog':
            try:
                blog = BlogPost.objects.get(id=object_id)
                content_owner = blog.author
            except BlogPost.DoesNotExist:
                pass
        
        # Create notification if content owner is different from current user
        if content_owner and content_owner != request.user:
            notification_type_map = {
                'like': 'like',
                'follow': 'follow',
                'comment': 'comment',
                'reply': 'reply'
            }
            
            EnhancedNotification.objects.create(
                recipient=content_owner,
                sender=request.user,
                notification_type=notification_type_map[interaction_type],
                title=f"New {interaction_type.title()}",
                message=f"{request.user.get_full_name()} {interaction_type}d your {content_type}",
                content_type=content_type,
                object_id=object_id,
                metadata=metadata
            )
    
    return Response({
        'interaction': UserInteractionSerializer(interaction).data,
        'created': created
    }, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)


# =============================================================================
# HELPER FUNCTIONS FOR HOME FEED
# =============================================================================

def get_home_feed_items(queryset, engagement_fields=['views_count', 'likes_count'], limit=None):
    """
    Get items for home feed with logic:
    1. Get all sponsored/featured items (if model has is_featured field)
    2. Get trending items (sorted by engagement)
    3. If trending > 50 items, take top 10% and randomize
    4. Combine sponsored + randomized trending
    
    Args:
        queryset: Base queryset to filter from
        engagement_fields: List of fields to use for engagement sorting
        limit: Optional limit for final result
    """
    import random
    from django.db.models import F, Sum
    
    # Check if model has is_featured field
    model = queryset.model
    has_featured_field = hasattr(model, '_meta') and any(
        field.name == 'is_featured' for field in model._meta.get_fields()
    )
    
    # Get all sponsored/featured items (only if model has the field)
    if has_featured_field:
        sponsored = list(queryset.filter(is_featured=True))
        # Get trending items (excluding featured) ordered by engagement
        trending_queryset = queryset.exclude(is_featured=True)
    else:
        # If no is_featured field, no sponsored items
        sponsored = []
        trending_queryset = queryset
    
    # Get trending items (sorted by engagement)
    # Calculate engagement score as sum of engagement fields
    from django.db.models import F
    
    # Build ordering by multiple fields (primary, secondary, etc.)
    # Use negative for descending order
    order_by_fields = [f'-{field}' for field in engagement_fields]
    
    # Get trending items ordered by engagement
    trending = trending_queryset.order_by(*order_by_fields)
    
    trending_list = list(trending)
    trending_count = len(trending_list)
    
    # If we have more than 50 trending items, take top 10% and randomize
    if trending_count > 50:
        top_10_percent = max(1, int(trending_count * 0.1))  # At least 1 item
        top_trending = trending_list[:top_10_percent]
        random.shuffle(top_trending)
        selected_trending = top_trending
    else:
        # If less than 50, just randomize all trending
        random.shuffle(trending_list)
        selected_trending = trending_list
    
    # Combine: sponsored first, then randomized trending
    result = sponsored + selected_trending
    
    # Apply limit if specified
    if limit:
        result = result[:limit]
    
    return result


# =============================================================================
# VIEWSETS FOR SEPARATE LISTING MODELS
# =============================================================================

class HouseRentalViewSet(viewsets.ModelViewSet):
    queryset = HouseRental.objects.filter(approved=True)
    serializer_class = HouseRentalSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        # Only show approved listings to everyone
        # Users can see their own unapproved listings only when accessing their own listings
        if self.request.user.is_authenticated:
            # For list view, only show approved
            if self.action == 'list':
                # Check if user_id query param is provided (for MyPosts screen)
                user_id = self.request.query_params.get('user_id')
                if user_id and str(self.request.user.id) == str(user_id):
                    # User viewing their own posts - show all (approved and unapproved)
                    return HouseRental.objects.filter(user_id=user_id)
                # Check for trending/featured filter
                trending = self.request.query_params.get('trending', '').lower() == 'true'
                featured = self.request.query_params.get('featured', '').lower() == 'true'
                queryset = HouseRental.objects.filter(approved=True)
                if trending:
                    # Show items with high engagement (views, likes)
                    queryset = queryset.order_by('-views_count', '-likes_count')[:10]
                elif featured:
                    queryset = queryset.filter(is_featured=True)
                return queryset
            # For detail/update/delete, allow users to access their own unapproved listings
            elif self.action in ['retrieve', 'update', 'partial_update', 'destroy']:
                queryset = HouseRental.objects.filter(approved=True)
                user_unapproved = HouseRental.objects.filter(user=self.request.user, approved=False)
                return (queryset | user_unapproved).distinct()
        # Default: only approved
        return HouseRental.objects.filter(approved=True)
    
    def perform_create(self, serializer):
        """Set the user from the request and send notification to agent if selected"""
        house_rental = serializer.save(user=self.request.user)
        
        # If an agent is selected, send them a notification
        if house_rental.agent:
            try:
                from django.db import transaction
                from api.models import EnhancedNotification
                
                def create_notification():
                    EnhancedNotification.objects.create(
                        recipient=house_rental.agent,
                        sender=house_rental.user,
                        notification_type='agent_assigned',
                        title='You have been assigned to a house rental',
                        message=f'You have been selected to handle the house rental listing "{house_rental.title}". You can view the listing details and contact information in your Agent Dashboard.',
                        priority='normal',
                        content_type='house_rental',
                        object_id=None,  # HouseRental uses integer ID, not UUID
                        action_url=f'/house-rentals/{house_rental.id}',
                        metadata={
                            'house_rental_id': house_rental.id,
                            'title': house_rental.title,
                            'client_name': house_rental.user.get_full_name() or house_rental.user.username,
                        }
                    )
                
                transaction.on_commit(create_notification)
            except Exception as e:
                print(f"Error creating agent assignment notification: {e}")
    
    @action(detail=False, methods=['get'])
    def my_assignments(self, request):
        """Get all house rentals assigned to the current agent"""
        if not request.user.is_authenticated:
            return Response({'error': 'Authentication required'}, status=status.HTTP_401_UNAUTHORIZED)
        
        if not request.user.is_agent_certified:
            return Response({'error': 'Agent access required'}, status=status.HTTP_403_FORBIDDEN)
        
        assigned_houses = HouseRental.objects.filter(agent=request.user).order_by('-created_at')
        serializer = self.get_serializer(assigned_houses, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def trending(self, request):
        """Get trending house rentals (high engagement)"""
        trending = HouseRental.objects.filter(approved=True).order_by('-views_count', '-likes_count')[:10]
        serializer = self.get_serializer(trending, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def featured(self, request):
        """Get featured house rentals"""
        featured = HouseRental.objects.filter(approved=True, is_featured=True)
        serializer = self.get_serializer(featured, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def home_feed(self, request):
        """Get house rentals for home feed with smart trending + sponsored logic"""
        queryset = HouseRental.objects.filter(approved=True)
        feed_items = get_home_feed_items(
            queryset,
            engagement_fields=['views_count', 'likes_count'],
            limit=None
        )
        serializer = self.get_serializer(feed_items, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def like(self, request, pk=None):
        house_rental = self.get_object()
        user_id = request.data.get('user_id')
        
        if not user_id:
            return Response({'error': 'user_id is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Check if user already liked
        liked_by = house_rental.liked_by or []
        if str(user_id) in liked_by:
            return Response({'error': 'User already liked this house rental'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Add user to liked_by and increment likes_count
        liked_by.append(str(user_id))
        house_rental.liked_by = liked_by
        house_rental.likes_count += 1
        house_rental.save()
        
        return Response({
            'likes_count': house_rental.likes_count,
            'message': 'House rental liked successfully'
        })

    @action(detail=True, methods=['post'])
    def view(self, request, pk=None):
        house_rental = self.get_object()
        house_rental.views_count += 1
        house_rental.save()
        
        return Response({
            'views_count': house_rental.views_count,
            'message': 'View recorded successfully'
        })

    @action(detail=True, methods=['post'])
    def rate(self, request, pk=None):
        house_rental = self.get_object()
        user_id = request.data.get('user_id')
        rating = request.data.get('rating')
        
        if not user_id or not rating:
            return Response({'error': 'user_id and rating are required'}, status=status.HTTP_400_BAD_REQUEST)
        
        if not (1 <= int(rating) <= 5):
            return Response({'error': 'Rating must be between 1 and 5'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Check if user already rated
        if str(user_id) in house_rental.rated_by:
            return Response({'error': 'User already rated this house rental'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Calculate new average rating
        current_rating = float(house_rental.rating) if house_rental.rating else 0
        current_reviews = house_rental.reviews_count
        new_reviews_count = current_reviews + 1
        new_rating = ((current_rating * current_reviews) + int(rating)) / new_reviews_count
        
        # Update house rental
        house_rental.rating = round(new_rating, 1)
        house_rental.reviews_count = new_reviews_count
        house_rental.rated_by.append(str(user_id))
        house_rental.save()
        
        return Response({
            'rating': house_rental.rating,
            'reviews_count': house_rental.reviews_count,
            'message': 'Rating submitted successfully'
        })


class AuctionViewSet(viewsets.ModelViewSet):
    queryset = Auction.objects.filter(approved=True)
    serializer_class = AuctionSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        # Only show approved listings to everyone
        # Users can see their own unapproved listings only when accessing their own listings
        if self.request.user.is_authenticated:
            # For list view, only show approved
            if self.action == 'list':
                # Check if user_id query param is provided (for MyPosts screen)
                user_id = self.request.query_params.get('user_id')
                if user_id and str(self.request.user.id) == str(user_id):
                    # User viewing their own posts - show all (approved and unapproved)
                    return Auction.objects.filter(user_id=user_id)
                # Check for trending/featured filter
                trending = self.request.query_params.get('trending', '').lower() == 'true'
                featured = self.request.query_params.get('featured', '').lower() == 'true'
                queryset = Auction.objects.filter(approved=True)
                if trending:
                    queryset = queryset.order_by('-views_count', '-bids_count')[:10]
                elif featured:
                    queryset = queryset.filter(is_featured=True)
                return queryset
            # For detail/update/delete, allow users to access their own unapproved listings
            elif self.action in ['retrieve', 'update', 'partial_update', 'destroy']:
                queryset = Auction.objects.filter(approved=True)
                user_unapproved = Auction.objects.filter(user=self.request.user, approved=False)
                return (queryset | user_unapproved).distinct()
        # Default: only approved
        return Auction.objects.filter(approved=True)
    
    def perform_create(self, serializer):
        """Set the user from the request and send notification to agent if selected"""
        auction = serializer.save(user=self.request.user)
        
        # If an agent is selected, send them a notification
        if auction.agent:
            try:
                from django.db import transaction
                from api.models import EnhancedNotification
                
                def create_notification():
                    EnhancedNotification.objects.create(
                        recipient=auction.agent,
                        sender=auction.user,
                        notification_type='agent_assigned',
                        title='You have been assigned to an auction',
                        message=f'You have been selected to handle the auction listing "{auction.title}". You can view the listing details and contact information in your Agent Dashboard.',
                        priority='normal',
                        content_type='auction',
                        object_id=None,  # Auction uses integer ID, not UUID
                        action_url=f'/auctions/{auction.id}',
                        metadata={
                            'auction_id': auction.id,
                            'title': auction.title,
                            'client_name': auction.user.get_full_name() or auction.user.username,
                        }
                    )
                
                transaction.on_commit(create_notification)
            except Exception as e:
                print(f"Error creating agent assignment notification: {e}")
    
    @action(detail=False, methods=['get'])
    def my_assignments(self, request):
        """Get all auctions assigned to the current agent"""
        if not request.user.is_authenticated:
            return Response({'error': 'Authentication required'}, status=status.HTTP_401_UNAUTHORIZED)
        
        if not request.user.is_agent_certified:
            return Response({'error': 'Agent access required'}, status=status.HTTP_403_FORBIDDEN)
        
        assigned_auctions = Auction.objects.filter(agent=request.user).order_by('-created_at')
        serializer = self.get_serializer(assigned_auctions, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def trending(self, request):
        """Get trending auctions (high engagement)"""
        trending = Auction.objects.filter(approved=True).order_by('-views_count', '-bids_count')[:10]
        serializer = self.get_serializer(trending, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def featured(self, request):
        """Get featured auctions"""
        featured = Auction.objects.filter(approved=True, is_featured=True)
        serializer = self.get_serializer(featured, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def home_feed(self, request):
        """Get auctions for home feed with smart trending + sponsored logic"""
        queryset = Auction.objects.filter(approved=True)
        feed_items = get_home_feed_items(
            queryset,
            engagement_fields=['views_count', 'bids_count'],
            limit=None
        )
        serializer = self.get_serializer(feed_items, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def bid(self, request, pk=None):
        auction = self.get_object()
        user_id = request.data.get('user_id')
        bid_amount = request.data.get('bid_amount')
        
        if not user_id or not bid_amount:
            return Response({'error': 'user_id and bid_amount are required'}, status=status.HTTP_400_BAD_REQUEST)
        
        bid_amount = float(bid_amount)
        
        # Check if bid is higher than current bid
        if auction.current_bid and bid_amount <= auction.current_bid:
            return Response({'error': 'Bid must be higher than current bid'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Update auction
        auction.current_bid = bid_amount
        auction.bids_count += 1
        auction.save()
        
        return Response({
            'current_bid': auction.current_bid,
            'bids_count': auction.bids_count,
            'message': 'Bid placed successfully'
        })

    @action(detail=True, methods=['post'])
    def like(self, request, pk=None):
        auction = self.get_object()
        user_id = request.data.get('user_id')
        
        if not user_id:
            return Response({'error': 'user_id is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Check if user already liked
        liked_by = auction.attributes.get('liked_by', [])
        if str(user_id) in liked_by:
            return Response({'error': 'User already liked this auction'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Add user to liked_by and increment likes_count
        liked_by.append(str(user_id))
        auction.attributes['liked_by'] = liked_by
        auction.likes_count += 1
        auction.save()
        
        return Response({
            'likes_count': auction.likes_count,
            'message': 'Auction liked successfully'
        })

    @action(detail=True, methods=['post'])
    def view(self, request, pk=None):
        auction = self.get_object()
        auction.views_count += 1
        auction.save()
        
        return Response({
            'views_count': auction.views_count,
            'message': 'View recorded successfully'
        })


class VehicleHireViewSet(viewsets.ModelViewSet):
    queryset = VehicleHire.objects.filter(approved=True)
    serializer_class = VehicleHireSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        # Only show approved listings to everyone
        # Users can see their own unapproved listings only when accessing their own listings
        if self.request.user.is_authenticated:
            # For list view, only show approved
            if self.action == 'list':
                # Check if user_id query param is provided (for MyPosts screen)
                user_id = self.request.query_params.get('user_id')
                if user_id and str(self.request.user.id) == str(user_id):
                    # User viewing their own posts - show all (approved and unapproved)
                    return VehicleHire.objects.filter(user_id=user_id)
                return VehicleHire.objects.filter(approved=True)
            # For detail/update/delete, allow users to access their own unapproved listings
            elif self.action in ['retrieve', 'update', 'partial_update', 'destroy']:
                queryset = VehicleHire.objects.filter(approved=True)
                user_unapproved = VehicleHire.objects.filter(user=self.request.user, approved=False)
                return (queryset | user_unapproved).distinct()
        # Default: only approved
        return VehicleHire.objects.filter(approved=True)
    
    def perform_create(self, serializer):
        """Set the user from the request and send notification to agent if selected"""
        vehicle_hire = serializer.save(user=self.request.user)
        
        # If an agent is selected, send them a notification
        if vehicle_hire.agent:
            try:
                from django.db import transaction
                from api.models import EnhancedNotification
                
                def create_notification():
                    EnhancedNotification.objects.create(
                        recipient=vehicle_hire.agent,
                        sender=vehicle_hire.user,
                        notification_type='agent_assigned',
                        title='You have been assigned to a vehicle hire',
                        message=f'You have been selected to handle the vehicle hire listing "{vehicle_hire.title}". You can view the listing details and contact information in your Agent Dashboard.',
                        priority='normal',
                        content_type='vehicle_hire',
                        object_id=None,  # VehicleHire uses integer ID, not UUID
                        action_url=f'/vehicle-hires/{vehicle_hire.id}',
                        metadata={
                            'vehicle_hire_id': vehicle_hire.id,
                            'title': vehicle_hire.title,
                            'client_name': vehicle_hire.user.get_full_name() or vehicle_hire.user.username,
                        }
                    )
                
                transaction.on_commit(create_notification)
            except Exception as e:
                print(f"Error creating agent assignment notification: {e}")
    
    @action(detail=False, methods=['get'])
    def my_assignments(self, request):
        """Get all vehicle hires assigned to the current agent"""
        if not request.user.is_authenticated:
            return Response({'error': 'Authentication required'}, status=status.HTTP_401_UNAUTHORIZED)
        
        if not request.user.is_agent_certified:
            return Response({'error': 'Agent access required'}, status=status.HTTP_403_FORBIDDEN)
        
        assigned_vehicles = VehicleHire.objects.filter(agent=request.user).order_by('-created_at')
        serializer = self.get_serializer(assigned_vehicles, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def like(self, request, pk=None):
        vehicle = self.get_object()
        user_id = request.data.get('user_id')
        
        if not user_id:
            return Response({'error': 'user_id is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Check if user already liked
        liked_by = vehicle.attributes.get('liked_by', [])
        if str(user_id) in liked_by:
            return Response({'error': 'User already liked this vehicle'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Add user to liked_by and increment likes_count
        liked_by.append(str(user_id))
        vehicle.attributes['liked_by'] = liked_by
        vehicle.likes_count += 1
        vehicle.save()
        
        return Response({
            'likes_count': vehicle.likes_count,
            'message': 'Vehicle liked successfully'
        })

    @action(detail=True, methods=['post'])
    def view(self, request, pk=None):
        vehicle = self.get_object()
        vehicle.views_count += 1
        vehicle.save()
        
        return Response({
            'views_count': vehicle.views_count,
            'message': 'View recorded successfully'
        })
    
    @action(detail=False, methods=['get'])
    def home_feed(self, request):
        """Get vehicle hires for home feed with smart trending + sponsored logic"""
        queryset = VehicleHire.objects.filter(approved=True)
        feed_items = get_home_feed_items(
            queryset,
            engagement_fields=['views_count', 'likes_count'],
            limit=None
        )
        serializer = self.get_serializer(feed_items, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def rate(self, request, pk=None):
        vehicle = self.get_object()
        user_id = request.data.get('user_id')
        rating = request.data.get('rating')
        
        if not user_id or not rating:
            return Response({'error': 'user_id and rating are required'}, status=status.HTTP_400_BAD_REQUEST)
        
        if not (1 <= int(rating) <= 5):
            return Response({'error': 'Rating must be between 1 and 5'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Check if user already rated
        if str(user_id) in vehicle.rated_by:
            return Response({'error': 'User already rated this vehicle'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Calculate new average rating
        current_rating = float(vehicle.rating) if vehicle.rating else 0
        current_reviews = vehicle.reviews_count
        new_reviews_count = current_reviews + 1
        new_rating = ((current_rating * current_reviews) + int(rating)) / new_reviews_count
        
        # Update vehicle
        vehicle.rating = round(new_rating, 1)
        vehicle.reviews_count = new_reviews_count
        vehicle.rated_by.append(str(user_id))
        vehicle.save()
        
        return Response({
            'rating': vehicle.rating,
            'reviews_count': vehicle.reviews_count,
            'message': 'Rating submitted successfully'
        })


class JobViewSet(viewsets.ModelViewSet):
    queryset = Job.objects.filter(approved=True)
    serializer_class = JobSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        # Only show approved jobs to everyone
        # Users can see their own unapproved jobs only when accessing their own jobs
        if self.request.user.is_authenticated:
            # For list view, only show approved
            if self.action == 'list':
                # Check if user_id query param is provided (for MyPosts screen)
                user_id = self.request.query_params.get('user_id')
                if user_id and str(self.request.user.id) == str(user_id):
                    # User viewing their own posts - show all (approved and unapproved)
                    return Job.objects.filter(user_id=user_id)
                # Filter by status if provided
                status = self.request.query_params.get('status')
                if status:
                    return Job.objects.filter(approved=True, status=status)
                # Only show open jobs by default (available=True)
                available = self.request.query_params.get('available')
                if available is not None:
                    return Job.objects.filter(approved=True, available=available.lower() == 'true')
                return Job.objects.filter(approved=True, available=True)
            # For detail/update/delete, allow users to access their own unapproved jobs
            elif self.action in ['retrieve', 'update', 'partial_update', 'destroy']:
                queryset = Job.objects.filter(approved=True)
                user_unapproved = Job.objects.filter(user=self.request.user, approved=False)
                return (queryset | user_unapproved).distinct()
        # Default: only approved and open jobs
        return Job.objects.filter(approved=True, available=True)

    def perform_create(self, serializer):
        """Set the user from the request and send notification to agent if selected"""
        job = serializer.save(user=self.request.user)
        
        # If an agent is selected, send them a notification
        if job.agent:
            try:
                from django.db import transaction
                from api.models import EnhancedNotification
                
                def create_notification():
                    EnhancedNotification.objects.create(
                        recipient=job.agent,
                        sender=job.user,
                        notification_type='agent_assigned',
                        title='You have been assigned to a job',
                        message=f'You have been selected to handle the job posting "{job.title}". You can view the job details and contact information in your Agent Dashboard.',
                        priority='normal',
                        content_type='job',
                        object_id=None,  # Job uses integer ID, not UUID
                        action_url=f'/agent/jobs/{job.id}',
                        metadata={
                            'job_id': job.id,
                            'job_title': job.title,
                            'client_name': job.user.get_full_name() or job.user.username,
                        }
                    )
                
                transaction.on_commit(create_notification)
            except Exception as e:
                print(f"Error creating agent assignment notification: {e}")

    @action(detail=True, methods=['post'])
    def like(self, request, pk=None):
        job = self.get_object()
        user_id = request.data.get('user_id')
        
        if not user_id:
            return Response({'error': 'user_id is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Initialize liked_by if None
        if job.liked_by is None:
            job.liked_by = []
        
        # Check if user already liked
        if str(user_id) in job.liked_by:
            # Unlike
            job.liked_by.remove(str(user_id))
            job.likes_count = max(0, job.likes_count - 1)
        else:
            # Like
            job.liked_by.append(str(user_id))
            job.likes_count += 1
        
        job.save()
        return Response({
            'likes_count': job.likes_count,
            'is_liked': str(user_id) in job.liked_by,
            'message': 'Job liked successfully'
        })

    @action(detail=True, methods=['post'])
    def report(self, request, pk=None):
        """Report a job for admin review"""
        job = self.get_object()
        user_id = request.data.get('user_id')
        reason = request.data.get('reason', 'User reported job')
        
        if not user_id:
            return Response({'error': 'User ID is required'}, status=400)
        
        # Create UserInteraction record
        from api.models import UserInteraction
        try:
            from api.models import User
            user = User.objects.get(id=user_id)
            UserInteraction.objects.create(
                user=user,
                interaction_type='report',
                content_type='job',
                object_id=str(job.id),
                metadata={'reason': reason}
            )
        except Exception as e:
            print(f"Error creating UserInteraction for report: {e}")
            pass
        
        return Response({
            'message': 'Job has been reported. Administrators will review it.',
            'is_reported': True
        })

    @action(detail=True, methods=['post'])
    def view(self, request, pk=None):
        job = self.get_object()
        job.views_count += 1
        job.save()
        
        return Response({
            'views_count': job.views_count,
            'message': 'View recorded successfully'
        })
    
    @action(detail=False, methods=['get'])
    def reported(self, request):
        """Get all reported jobs (admin only)"""
        if not request.user.is_authenticated or not request.user.is_staff:
            return Response({'error': 'Admin access required'}, status=status.HTTP_403_FORBIDDEN)
        
        # Get jobs that have been reported via UserInteraction
        from api.models import UserInteraction
        reported_interactions = UserInteraction.objects.filter(
            interaction_type='report',
            content_type='job'
        ).values_list('object_id', flat=True)
        
        reported_jobs = Job.objects.filter(id__in=reported_interactions)
        serializer = JobSerializer(reported_jobs, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def my_assignments(self, request):
        """Get all jobs assigned to the current agent"""
        if not request.user.is_authenticated:
            return Response({'error': 'Authentication required'}, status=status.HTTP_401_UNAUTHORIZED)
        
        if not request.user.is_agent_certified:
            return Response({'error': 'Agent access required'}, status=status.HTTP_403_FORBIDDEN)
        
        assigned_jobs = Job.objects.filter(agent=request.user).order_by('-created_at')
        serializer = JobSerializer(assigned_jobs, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def all_assignments(self, request):
        """Get all posts (jobs, houses, vehicles, auctions) assigned to the current agent"""
        if not request.user.is_authenticated:
            return Response({'error': 'Authentication required'}, status=status.HTTP_401_UNAUTHORIZED)
        
        if not request.user.is_agent_certified:
            return Response({'error': 'Agent access required'}, status=status.HTTP_403_FORBIDDEN)
        
        # Get all assigned items
        jobs = Job.objects.filter(agent=request.user).order_by('-created_at')
        houses = HouseRental.objects.filter(agent=request.user).order_by('-created_at')
        vehicles = VehicleHire.objects.filter(agent=request.user).order_by('-created_at')
        auctions = Auction.objects.filter(agent=request.user).order_by('-created_at')
        listings = Listing.objects.filter(agent=request.user).order_by('-created_at')
        
        # Serialize all
        from .serializers import HouseRentalSerializer, VehicleHireSerializer, AuctionSerializer, ListingSerializer
        
        return Response({
            'jobs': JobSerializer(jobs, many=True).data,
            'houses': HouseRentalSerializer(houses, many=True).data,
            'vehicles': VehicleHireSerializer(vehicles, many=True).data,
            'auctions': AuctionSerializer(auctions, many=True).data,
            'listings': ListingSerializer(listings, many=True).data,
        })
    
    @action(detail=False, methods=['get'])
    def home_feed(self, request):
        """Get jobs for home feed with smart trending + sponsored logic"""
        queryset = Job.objects.filter(approved=True, available=True)
        feed_items = get_home_feed_items(
            queryset,
            engagement_fields=['views_count', 'likes_count'],
            limit=None
        )
        serializer = self.get_serializer(feed_items, many=True)
        return Response(serializer.data)


class InstitutionViewSet(viewsets.ModelViewSet):
    queryset = Institution.objects.filter(approved=True)
    serializer_class = InstitutionSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        # Allow users to see their own unapproved listings
        queryset = Institution.objects.filter(approved=True)
        if self.request.user.is_authenticated:
            user_unapproved = Institution.objects.filter(user=self.request.user, approved=False)
            queryset = queryset | user_unapproved
        return queryset.distinct()

    @action(detail=True, methods=['post'])
    def like(self, request, pk=None):
        institution = self.get_object()
        user_id = request.data.get('user_id')
        
        if not user_id:
            return Response({'error': 'user_id is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Check if user already liked
        liked_by = institution.attributes.get('liked_by', [])
        if str(user_id) in liked_by:
            return Response({'error': 'User already liked this institution'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Add user to liked_by and increment likes_count
        liked_by.append(str(user_id))
        institution.attributes['liked_by'] = liked_by
        institution.likes_count += 1
        institution.save()
        
        return Response({
            'likes_count': institution.likes_count,
            'message': 'Institution liked successfully'
        })

    @action(detail=True, methods=['post'])
    def view(self, request, pk=None):
        institution = self.get_object()
        institution.views_count += 1
        institution.save()
        
        return Response({
            'views_count': institution.views_count,
            'message': 'View recorded successfully'
        })

    @action(detail=True, methods=['post'])
    def rate(self, request, pk=None):
        institution = self.get_object()
        user_id = request.data.get('user_id')
        rating = request.data.get('rating')
        
        if not user_id or not rating:
            return Response({'error': 'user_id and rating are required'}, status=status.HTTP_400_BAD_REQUEST)
        
        if not (1 <= int(rating) <= 5):
            return Response({'error': 'Rating must be between 1 and 5'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Check if user already rated
        if str(user_id) in institution.rated_by:
            return Response({'error': 'User already rated this institution'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Calculate new average rating
        current_rating = float(institution.rating) if institution.rating else 0
        current_reviews = institution.reviews_count
        new_reviews_count = current_reviews + 1
        new_rating = ((current_rating * current_reviews) + int(rating)) / new_reviews_count
        
        # Update institution
        institution.rating = round(new_rating, 1)
        institution.reviews_count = new_reviews_count
        institution.rated_by.append(str(user_id))
        institution.save()
        
        return Response({
            'rating': institution.rating,
            'reviews_count': institution.reviews_count,
            'message': 'Rating submitted successfully'
        })


class SportsEventViewSet(viewsets.ModelViewSet):
    queryset = SportsEvent.objects.all()
    serializer_class = SportsEventSerializer
    permission_classes = [IsAuthenticated]

    @action(detail=True, methods=['post'])
    def like(self, request, pk=None):
        event = self.get_object()
        user_id = request.data.get('user_id')
        
        if not user_id:
            return Response({'error': 'user_id is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Check if user already liked
        liked_by = event.attributes.get('liked_by', [])
        if str(user_id) in liked_by:
            return Response({'error': 'User already liked this event'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Add user to liked_by and increment likes_count
        liked_by.append(str(user_id))
        event.attributes['liked_by'] = liked_by
        event.likes_count += 1
        event.save()
        
        return Response({
            'likes_count': event.likes_count,
            'message': 'Event liked successfully'
        })

    @action(detail=True, methods=['post'])
    def view(self, request, pk=None):
        event = self.get_object()
        event.views_count += 1
        event.save()
        
        return Response({
            'views_count': event.views_count,
            'message': 'View recorded successfully'
        })

    @action(detail=True, methods=['post'])
    def register(self, request, pk=None):
        event = self.get_object()
        user_id = request.data.get('user_id')
        
        if not user_id:
            return Response({'error': 'user_id is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Check if user already registered
        registered_by = event.attributes.get('registered_by', [])
        if str(user_id) in registered_by:
            return Response({'error': 'User already registered for this event'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Check if event is full
        if event.max_participants and event.participants_count >= event.max_participants:
            return Response({'error': 'Event is full'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Add user to registered_by and increment participants_count
        registered_by.append(str(user_id))
        event.attributes['registered_by'] = registered_by
        event.participants_count += 1
        event.save()
        
        return Response({
            'participants_count': event.participants_count,
            'message': 'Registered successfully'
        })


class ExploreItemViewSet(viewsets.ModelViewSet):
    queryset = ExploreItem.objects.filter(approved=True)
    serializer_class = ExploreItemSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Allow users to see their own unapproved listings"""
        queryset = ExploreItem.objects.filter(approved=True)
        if self.request.user.is_authenticated:
            user_unapproved = ExploreItem.objects.filter(user=self.request.user, approved=False)
            queryset = queryset | user_unapproved
        return queryset.distinct()
    
    def perform_create(self, serializer):
        """Set the user from the request"""
        serializer.save(user=self.request.user)
    
    @action(detail=True, methods=['post'])
    def report(self, request, pk=None):
        """Report an explore item for admin review"""
        item = self.get_object()
        user = request.user
        reason = request.data.get('reason', 'User reported explore item')
        
        # Store report in UserInteraction to track reports
        from api.models import UserInteraction
        UserInteraction.objects.create(
            user=user,
            interaction_type='report',
            content_type='explore_item',
            object_id=str(item.id),
            metadata={'reason': reason}
        )
        
        return Response({
            'message': 'Explore item has been reported. Administrators will review it.',
            'is_reported': True
        })
    
    @action(detail=False, methods=['get'])
    def reported(self, request):
        """Get all reported explore items (admin only)"""
        if not request.user.is_authenticated or not request.user.is_staff:
            return Response({'error': 'Admin access required'}, status=status.HTTP_403_FORBIDDEN)
        
        # Get explore items that have been reported via UserInteraction
        from api.models import UserInteraction
        reported_interactions = UserInteraction.objects.filter(
            interaction_type='report',
            content_type='explore_item'
        ).values_list('object_id', flat=True)
        
        reported_items = ExploreItem.objects.filter(id__in=reported_interactions)
        serializer = ExploreItemSerializer(reported_items, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def like(self, request, pk=None):
        """Like an explore item"""
        item = self.get_object()
        user = request.user
        
        # Initialize lists if None
        if item.liked_by is None:
            item.liked_by = []
        if item.disliked_by is None:
            item.disliked_by = []
        
        # Check if already liked
        if str(user.id) in item.liked_by:
            # Unlike
            item.liked_by.remove(str(user.id))
            item.likes_count = max(0, item.likes_count - 1)
        else:
            # Like
            if str(user.id) in item.disliked_by:
                # Remove from dislikes if previously disliked
                item.disliked_by.remove(str(user.id))
                item.dislikes_count = max(0, item.dislikes_count - 1)
            item.liked_by.append(str(user.id))
            item.likes_count += 1
        
        item.save()
        return Response({
            'likes_count': item.likes_count,
            'dislikes_count': item.dislikes_count,
            'is_liked': str(user.id) in item.liked_by,
            'is_disliked': str(user.id) in item.disliked_by
        })
    
    @action(detail=True, methods=['post'])
    def dislike(self, request, pk=None):
        """Dislike an explore item"""
        item = self.get_object()
        user = request.user
        
        # Initialize lists if None
        if item.liked_by is None:
            item.liked_by = []
        if item.disliked_by is None:
            item.disliked_by = []
        
        # Check if already disliked
        if str(user.id) in item.disliked_by:
            # Remove dislike
            item.disliked_by.remove(str(user.id))
            item.dislikes_count = max(0, item.dislikes_count - 1)
        else:
            # Dislike
            if str(user.id) in item.liked_by:
                # Remove from likes if previously liked
                item.liked_by.remove(str(user.id))
                item.likes_count = max(0, item.likes_count - 1)
            item.disliked_by.append(str(user.id))
            item.dislikes_count += 1
        
        item.save()
        return Response({
            'likes_count': item.likes_count,
            'dislikes_count': item.dislikes_count,
            'is_liked': str(user.id) in item.liked_by,
            'is_disliked': str(user.id) in item.disliked_by
        })
    
    @action(detail=False, methods=['post'])
    def offer(self, request):
        """Create an offer/buy request for an explore item"""
        item_id = request.data.get('item_id')
        offer_type = request.data.get('type')  # 'offer', 'buy', or 'bid'
        amount = request.data.get('amount')
        message = request.data.get('message', '')
        user = request.user
        
        if not item_id or not offer_type:
            return Response({'error': 'item_id and type are required'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            item = ExploreItem.objects.get(id=item_id, approved=True)
        except ExploreItem.DoesNotExist:
            return Response({'error': 'Item not found'}, status=status.HTTP_404_NOT_FOUND)
        
        # Don't allow users to offer on their own items
        if item.user.id == user.id:
            return Response({'error': 'You cannot offer on your own item'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Increment offers count
        item.offers_count += 1
        item.save()
        
        # Create notification for item owner
        from api.models import EnhancedNotification
        offer_type_display = offer_type.capitalize()
        amount_text = f" ${amount}" if amount else ""
        
        EnhancedNotification.objects.create(
            recipient=item.user,
            sender=user,
            notification_type='offer_received',
            title=f'New {offer_type_display}',
            message=f'{user.get_full_name() or user.username} {offer_type}ed{amount_text} on your item "{item.title}"',
            priority='normal',
            content_type='explore_item',
            object_id=str(item.id),
            action_url=f'/explore-items/{item.id}',
            metadata={
                'offer_type': offer_type,
                'amount': amount,
                'message': message,
                'item_title': item.title
            }
        )
        
        return Response({
            'message': f'Your {offer_type} has been submitted successfully',
            'offers_count': item.offers_count
        })
    
    def get_queryset(self):
        # Allow users to see their own unapproved listings
        queryset = ExploreItem.objects.filter(approved=True)
        if self.request.user.is_authenticated:
            user_unapproved = ExploreItem.objects.filter(user=self.request.user, approved=False)
            queryset = queryset | user_unapproved
        return queryset.distinct()

    @action(detail=True, methods=['post'])
    def like(self, request, pk=None):
        item = self.get_object()
        user_id = request.data.get('user_id')
        
        if not user_id:
            return Response({'error': 'user_id is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Check if user already liked
        liked_by = item.attributes.get('liked_by', [])
        if str(user_id) in liked_by:
            return Response({'error': 'User already liked this item'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Add user to liked_by and increment likes_count
        liked_by.append(str(user_id))
        item.attributes['liked_by'] = liked_by
        item.likes_count += 1
        item.save()
        
        return Response({
            'likes_count': item.likes_count,
            'message': 'Item liked successfully'
        })

    @action(detail=True, methods=['post'])
    def view(self, request, pk=None):
        item = self.get_object()
        item.views_count += 1
        item.save()
        
        return Response({
            'views_count': item.views_count,
            'message': 'View recorded successfully'
        })

    @action(detail=True, methods=['post'])
    def offer(self, request, pk=None):
        item = self.get_object()
        user_id = request.data.get('user_id')
        offer_amount = request.data.get('offer_amount')
        message = request.data.get('message', '')
        
        if not user_id:
            return Response({'error': 'user_id is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Add offer to item
        offers = item.attributes.get('offers', [])
        new_offer = {
            'user_id': str(user_id),
            'amount': offer_amount,
            'message': message,
            'created_at': timezone.now().isoformat()
        }
        offers.append(new_offer)
        item.attributes['offers'] = offers
        item.offers_count += 1
        item.save()
        
        return Response({
            'offers_count': item.offers_count,
            'message': 'Offer submitted successfully'
        })


# =============================================================================
# AGENT AND PAYMENT VIEWSETS
# =============================================================================

class PaymentConfigViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for payment configurations"""
    queryset = PaymentConfig.objects.filter(is_active=True)
    serializer_class = PaymentConfigSerializer
    permission_classes = [IsAuthenticated]
    
    @action(detail=False, methods=['get'])
    def by_service_type(self, request):
        """Get payment config by service type"""
        service_type = request.query_params.get('service_type')
        if not service_type:
            return Response({'error': 'service_type parameter required'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            config = PaymentConfig.objects.get(service_type=service_type, is_active=True)
            serializer = self.get_serializer(config)
            return Response(serializer.data)
        except PaymentConfig.DoesNotExist:
            return Response({'error': 'Payment configuration not found'}, status=status.HTTP_404_NOT_FOUND)


class AgentApplicationViewSet(viewsets.ModelViewSet):
    """ViewSet for agent applications"""
    queryset = AgentApplication.objects.all()
    serializer_class = AgentApplicationSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        if user.is_staff:
            return AgentApplication.objects.all()
        return AgentApplication.objects.filter(user=user)
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
    
    @action(detail=False, methods=['post'])
    def create_application(self, request):
        """Create a new agent application"""
        user = request.user
        
        # Check if user already has a pending or approved application
        existing = AgentApplication.objects.filter(
            user=user,
            status__in=['pending_payment', 'payment_completed', 'under_review', 'approved']
        ).first()
        
        if existing:
            return Response({
                'error': 'You already have an active agent application',
                'application': AgentApplicationSerializer(existing).data
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Get payment config from database
        try:
            payment_config = PaymentConfig.objects.get(service_type='agent_application', is_active=True)
        except PaymentConfig.DoesNotExist:
            return Response({
                'error': 'Payment configuration not found. Please contact support.'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Create application
        application = AgentApplication.objects.create(
            user=user,
            service_type='agent_application',
            payment_config=payment_config,
            payment_amount=payment_config.amount,
            payment_currency=payment_config.currency,
            status='pending_payment'
        )
        
        serializer = self.get_serializer(application)
        return Response({
            'application': serializer.data,
            'payment_url': payment_config.payment_url,
            'amount': str(payment_config.amount),
            'currency': payment_config.currency,
            'description': payment_config.description
        }, status=status.HTTP_201_CREATED)


@api_view(['GET'])
@permission_classes([AllowAny])  # Changed to AllowAny so it works without auth
def certified_agents_list(request):
    """Get list of certified agents (only discoverable ones)"""
    try:
        # Filter by certified and discoverable (default to True if not set)
        from django.db.models import Q
        agents = User.objects.filter(
            is_agent_certified=True, 
            is_active=True
        ).filter(
            Q(agent_discoverable=True) | Q(agent_discoverable__isnull=True)  # Include null as discoverable (default)
        )
        serializer = CertifiedAgentSerializer(agents, many=True)
        return Response(serializer.data)
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# =============================================================================
# COMPREHENSIVE SEARCH ENDPOINT
# =============================================================================

@api_view(['GET'])
@permission_classes([HasApiKeyOrAuthenticated])
def search(request):
    """
    Comprehensive search endpoint that searches across all content types.
    
    Query Parameters:
    - q: Search query (keywords)
    - type: Filter by content type (listing, event, blog, user, job, house_rental, vehicle_hire, auction, institution, sports_event)
    - location: Filter by location name or address
    - category: Filter by category ID
    - listing_type: Filter by listing type (for listings)
    - event_type: Filter by event type (for events)
    - limit: Number of results per type (default: 20)
    - offset: Pagination offset (default: 0)
    """
    from django.db.models import Q
    from django.db.models.functions import Lower
    
    query = request.query_params.get('q', '').strip()
    content_type = request.query_params.get('type', '').strip().lower()
    location_filter = request.query_params.get('location', '').strip()
    category_id = request.query_params.get('category')
    listing_type_filter = request.query_params.get('listing_type', '').strip()
    event_type_filter = request.query_params.get('event_type', '').strip()
    limit = int(request.query_params.get('limit', 20))
    offset = int(request.query_params.get('offset', 0))
    
    results = {
        'query': query,
        'filters': {
            'type': content_type if content_type else 'all',
            'location': location_filter,
            'category': category_id,
            'listing_type': listing_type_filter,
            'event_type': event_type_filter,
        },
        'results': {},
        'total_count': 0
    }
    
    # Build base Q objects for text search
    if query:
        # Split query into words for better matching
        query_words = query.split()
        text_q = Q()
        for word in query_words:
            text_q |= Q(title__icontains=word) | Q(description__icontains=word)
    else:
        text_q = Q()
    
    # Location filter
    location_q = Q()
    if location_filter:
        location_q = Q(
            Q(location__name__icontains=location_filter) |
            Q(address__icontains=location_filter) |
            Q(location__city__icontains=location_filter) |
            Q(location__state__icontains=location_filter) |
            Q(location__country__icontains=location_filter)
        )
    
    # Category filter
    category_q = Q()
    if category_id:
        try:
            category_q = Q(category_id=category_id) | Q(business_category_id=category_id)
        except ValueError:
            pass
    
    # Combined filters
    base_filters = text_q
    if location_q:
        base_filters &= location_q
    if category_q:
        base_filters &= category_q
    
    # Search Listings
    if not content_type or content_type == 'listing':
        listing_q = Listing.objects.filter(
            status='active',
            approved=True
        )
        
        if query:
            listing_q = listing_q.filter(
                Q(title__icontains=query) |
                Q(description__icontains=query) |
                Q(contact_name__icontains=query) |
                Q(attributes__icontains=query)
            )
        
        if location_filter:
            listing_q = listing_q.filter(
                Q(location__name__icontains=location_filter) |
                Q(address__icontains=location_filter) |
                Q(location__city__icontains=location_filter)
            )
        
        if category_id:
            listing_q = listing_q.filter(
                Q(category_id=category_id) | Q(business_category_id=category_id)
            )
        
        if listing_type_filter:
            listing_q = listing_q.filter(listing_type=listing_type_filter)
        
        listings = listing_q[offset:offset+limit]
        results['results']['listings'] = {
            'count': listing_q.count(),
            'data': SimpleListingSerializer(listings, many=True).data
        }
        results['total_count'] += listing_q.count()
    
    # Search Events
    if not content_type or content_type == 'event':
        event_q = Event.objects.filter(is_published=True)
        
        if query:
            event_q = event_q.filter(
                Q(title__icontains=query) |
                Q(description__icontains=query) |
                Q(venue_name__icontains=query) |
                Q(address__icontains=query)
            )
        
        if location_filter:
            event_q = event_q.filter(
                Q(location__name__icontains=location_filter) |
                Q(address__icontains=location_filter) |
                Q(venue_name__icontains=location_filter)
            )
        
        if category_id:
            event_q = event_q.filter(category_id=category_id)
        
        if event_type_filter:
            event_q = event_q.filter(event_type=event_type_filter)
        
        events = event_q[offset:offset+limit]
        results['results']['events'] = {
            'count': event_q.count(),
            'data': SimpleEventSerializer(events, many=True).data
        }
        results['total_count'] += event_q.count()
    
    # Search Blog Posts
    if not content_type or content_type == 'blog':
        blog_q = BlogPost.objects.filter(is_published=True)
        
        if query:
            blog_q = blog_q.filter(
                Q(title__icontains=query) |
                Q(content__icontains=query) |
                Q(excerpt__icontains=query) |
                Q(tags__icontains=query)
            )
        
        if category_id:
            blog_q = blog_q.filter(category_id=category_id)
        
        blogs = blog_q[offset:offset+limit]
        results['results']['blog_posts'] = {
            'count': blog_q.count(),
            'data': SimpleBlogPostSerializer(blogs, many=True).data
        }
        results['total_count'] += blog_q.count()
    
    # Search Users
    if not content_type or content_type == 'user':
        user_q = User.objects.filter(is_active=True)
        
        if query:
            user_q = user_q.filter(
                Q(username__icontains=query) |
                Q(first_name__icontains=query) |
                Q(last_name__icontains=query) |
                Q(business_name__icontains=query) |
                Q(email__icontains=query)
            )
        
        if location_filter:
            user_q = user_q.filter(
                Q(location__name__icontains=location_filter) |
                Q(address__icontains=location_filter)
            )
        
        users = user_q[offset:offset+limit]
        results['results']['users'] = {
            'count': user_q.count(),
            'data': SimpleUserSerializer(users, many=True).data
        }
        results['total_count'] += user_q.count()
    
    # Search Jobs
    if not content_type or content_type == 'job':
        job_q = Job.objects.filter(approved=True, status='active')
        
        if query:
            job_q = job_q.filter(
                Q(title__icontains=query) |
                Q(description__icontains=query) |
                Q(company__icontains=query) |
                Q(requirements__icontains=query)
            )
        
        if location_filter:
            job_q = job_q.filter(
                Q(location__icontains=location_filter) |
                Q(address__icontains=location_filter)
            )
        
        jobs = job_q[offset:offset+limit]
        results['results']['jobs'] = {
            'count': job_q.count(),
            'data': JobSerializer(jobs, many=True).data
        }
        results['total_count'] += job_q.count()
    
    # Search House Rentals
    if not content_type or content_type == 'house_rental':
        house_q = HouseRental.objects.filter(approved=True, status='active')
        
        if query:
            house_q = house_q.filter(
                Q(title__icontains=query) |
                Q(description__icontains=query) |
                Q(address__icontains=query)
            )
        
        if location_filter:
            house_q = house_q.filter(
                Q(location__icontains=location_filter) |
                Q(address__icontains=location_filter)
            )
        
        houses = house_q[offset:offset+limit]
        results['results']['house_rentals'] = {
            'count': house_q.count(),
            'data': HouseRentalSerializer(houses, many=True).data
        }
        results['total_count'] += house_q.count()
    
    # Search Vehicle Hires
    if not content_type or content_type == 'vehicle_hire':
        vehicle_q = VehicleHire.objects.filter(approved=True, status='available')
        
        if query:
            vehicle_q = vehicle_q.filter(
                Q(title__icontains=query) |
                Q(description__icontains=query) |
                Q(make__icontains=query) |
                Q(model__icontains=query) |
                Q(location__icontains=query)
            )
        
        if location_filter:
            vehicle_q = vehicle_q.filter(
                Q(location__icontains=location_filter) |
                Q(address__icontains=location_filter)
            )
        
        vehicles = vehicle_q[offset:offset+limit]
        results['results']['vehicle_hires'] = {
            'count': vehicle_q.count(),
            'data': VehicleHireSerializer(vehicles, many=True).data
        }
        results['total_count'] += vehicle_q.count()
    
    # Search Auctions
    if not content_type or content_type == 'auction':
        auction_q = Auction.objects.filter(approved=True, status='active')
        
        if query:
            auction_q = auction_q.filter(
                Q(title__icontains=query) |
                Q(description__icontains=query) |
                Q(location__icontains=query)
            )
        
        if location_filter:
            auction_q = auction_q.filter(
                Q(location__icontains=location_filter) |
                Q(address__icontains=location_filter)
            )
        
        if category_id:
            auction_q = auction_q.filter(category_id=category_id)
        
        auctions = auction_q[offset:offset+limit]
        results['results']['auctions'] = {
            'count': auction_q.count(),
            'data': AuctionSerializer(auctions, many=True).data
        }
        results['total_count'] += auction_q.count()
    
    # Search Institutions
    if not content_type or content_type == 'institution':
        institution_q = Institution.objects.filter(approved=True, status='active')
        
        if query:
            institution_q = institution_q.filter(
                Q(name__icontains=query) |
                Q(description__icontains=query) |
                Q(address__icontains=query) |
                Q(accreditation__icontains=query)
            )
        
        if location_filter:
            institution_q = institution_q.filter(
                Q(location__icontains=location_filter) |
                Q(address__icontains=location_filter)
            )
        
        institutions = institution_q[offset:offset+limit]
        results['results']['institutions'] = {
            'count': institution_q.count(),
            'data': InstitutionSerializer(institutions, many=True).data
        }
        results['total_count'] += institution_q.count()
    
    # Search Sports Events
    if not content_type or content_type == 'sports_event':
        sports_q = SportsEvent.objects.filter(approved=True, status='active')
        
        if query:
            sports_q = sports_q.filter(
                Q(title__icontains=query) |
                Q(description__icontains=query) |
                Q(sport_type__icontains=query) |
                Q(venue__icontains=query)
            )
        
        if location_filter:
            sports_q = sports_q.filter(
                Q(location__icontains=location_filter) |
                Q(venue__icontains=location_filter) |
                Q(address__icontains=location_filter)
            )
        
        if category_id:
            sports_q = sports_q.filter(category_id=category_id)
        
        sports_events = sports_q[offset:offset+limit]
        results['results']['sports_events'] = {
            'count': sports_q.count(),
            'data': SportsEventSerializer(sports_events, many=True).data
        }
        results['total_count'] += sports_q.count()
    
    return Response(results, status=status.HTTP_200_OK)
