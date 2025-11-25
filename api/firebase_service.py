"""
Firebase Cloud Messaging (FCM) service for sending push notifications.
This service integrates with the EnhancedNotification model to send push notifications via Firebase.
"""

import os
import requests
from django.conf import settings
from typing import Optional, Dict, List


class FirebaseService:
    """Service for sending push notifications via Firebase Cloud Messaging"""
    
    def __init__(self):
        self.server_key = getattr(settings, 'FIREBASE_SERVER_KEY', '')
        self.project_id = getattr(settings, 'FIREBASE_PROJECT_ID', '')
        self.fcm_url = 'https://fcm.googleapis.com/v1/projects/{}/messages:send'.format(self.project_id) if self.project_id else 'https://fcm.googleapis.com/fcm/send'
    
    def send_notification(
        self,
        fcm_token: str,
        title: str,
        body: str,
        data: Optional[Dict] = None,
        priority: str = 'normal'
    ) -> Optional[str]:
        """
        Send a push notification to a single device via FCM token.
        
        Args:
            fcm_token: Firebase Cloud Messaging token for the device
            title: Notification title
            body: Notification body/message
            data: Additional data payload (dict)
            priority: Notification priority ('normal' or 'high')
        
        Returns:
            FCM message ID if successful, None otherwise
        """
        if not self.server_key:
            print("Firebase server key not configured. Skipping push notification.")
            return None
        
        if not fcm_token:
            print("FCM token not provided. Skipping push notification.")
            return None
        
        # Prepare notification payload
        payload = {
            'notification': {
                'title': title,
                'body': body,
            },
            'data': data or {},
            'priority': 'high' if priority in ['high', 'urgent'] else 'normal',
        }
        
        # Use legacy FCM API if server key is provided
        if self.server_key and not self.project_id:
            headers = {
                'Authorization': f'key={self.server_key}',
                'Content-Type': 'application/json',
            }
            payload['to'] = fcm_token
            url = 'https://fcm.googleapis.com/fcm/send'
        else:
            # Use v1 API (requires OAuth token, more complex setup)
            # For now, fall back to legacy API
            headers = {
                'Authorization': f'key={self.server_key}',
                'Content-Type': 'application/json',
            }
            payload['to'] = fcm_token
            url = 'https://fcm.googleapis.com/fcm/send'
        
        try:
            response = requests.post(url, json=payload, headers=headers, timeout=10)
            response.raise_for_status()
            result = response.json()
            
            # Extract message ID from response
            message_id = result.get('message_id') or result.get('name', '').split('/')[-1] if result.get('name') else None
            
            if message_id:
                print(f"Push notification sent successfully. Message ID: {message_id}")
                return message_id
            else:
                print(f"Push notification sent but no message ID returned. Response: {result}")
                return 'sent'
                
        except requests.exceptions.RequestException as e:
            print(f"Error sending push notification: {str(e)}")
            return None
    
    def send_multiple_notifications(
        self,
        notifications: List[Dict]
    ) -> Dict[str, Optional[str]]:
        """
        Send multiple push notifications.
        
        Args:
            notifications: List of notification dicts, each containing:
                - fcm_token: FCM token
                - title: Notification title
                - body: Notification body
                - data: Optional data payload
                - priority: Optional priority
        
        Returns:
            Dict mapping notification index to message ID
        """
        results = {}
        for idx, notification in enumerate(notifications):
            message_id = self.send_notification(
                fcm_token=notification.get('fcm_token'),
                title=notification.get('title'),
                body=notification.get('body'),
                data=notification.get('data'),
                priority=notification.get('priority', 'normal')
            )
            results[str(idx)] = message_id
        return results
    
    def send_to_topic(
        self,
        topic: str,
        title: str,
        body: str,
        data: Optional[Dict] = None
    ) -> Optional[str]:
        """
        Send a notification to a topic (for broadcast notifications).
        
        Args:
            topic: FCM topic name
            title: Notification title
            body: Notification body
            data: Optional data payload
        
        Returns:
            FCM message ID if successful, None otherwise
        """
        if not self.server_key:
            print("Firebase server key not configured. Skipping topic notification.")
            return None
        
        payload = {
            'to': f'/topics/{topic}',
            'notification': {
                'title': title,
                'body': body,
            },
            'data': data or {},
            'priority': 'high',
        }
        
        headers = {
            'Authorization': f'key={self.server_key}',
            'Content-Type': 'application/json',
        }
        
        try:
            response = requests.post(
                'https://fcm.googleapis.com/fcm/send',
                json=payload,
                headers=headers,
                timeout=10
            )
            response.raise_for_status()
            result = response.json()
            message_id = result.get('message_id')
            return message_id
        except requests.exceptions.RequestException as e:
            print(f"Error sending topic notification: {str(e)}")
            return None


# Global instance
firebase_service = FirebaseService()


def send_push_notification_for_enhanced_notification(notification):
    """
    Helper function to send push notification for an EnhancedNotification instance.
    This should be called when creating or updating notifications.
    
    Args:
        notification: EnhancedNotification instance
    """
    # Check if user has FCM token stored
    # You may need to add an fcm_token field to the User model
    # For now, we'll check if it's in the user's preferences or metadata
    
    recipient = notification.recipient
    
    # Try to get FCM token from user preferences or a separate model
    # This is a placeholder - you'll need to implement FCM token storage
    fcm_token = getattr(recipient, 'fcm_token', None)
    
    # If no FCM token on user model, check preferences
    if not fcm_token:
        try:
            from api.models import NotificationPreference
            pref = NotificationPreference.objects.filter(
                user=recipient,
                notification_type=notification.notification_type,
                channel='push',
                is_enabled=True
            ).first()
            # FCM token might be stored elsewhere - implement based on your setup
        except:
            pass
    
    # Check user's notification preferences
    try:
        from api.models import NotificationPreference
        pref = NotificationPreference.objects.filter(
            user=recipient,
            notification_type=notification.notification_type,
            channel='push',
            is_enabled=True
        ).first()
        
        if not pref or not pref.is_enabled:
            print(f"Push notifications disabled for user {recipient.id} for type {notification.notification_type}")
            return None
    except Exception as e:
        print(f"Error checking notification preferences: {e}")
        # Continue anyway - default to enabled
    
    # If we have an FCM token, send the notification
    if fcm_token:
        message_id = firebase_service.send_notification(
            fcm_token=fcm_token,
            title=notification.title,
            body=notification.message,
            data={
                'notification_id': str(notification.id),
                'notification_type': notification.notification_type,
                'content_type': notification.content_type,
                'object_id': str(notification.object_id) if notification.object_id else '',
                'action_url': notification.action_url or '',
            },
            priority=notification.priority
        )
        
        if message_id:
            notification.firebase_message_id = message_id
            notification.push_sent = True
            notification.save(update_fields=['firebase_message_id', 'push_sent'])
            return message_id
    
    return None

