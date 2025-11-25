"""
Error handling utilities for consistent API error responses.
"""

from rest_framework.response import Response
from rest_framework import status
from django.core.exceptions import ValidationError, ObjectDoesNotExist, PermissionDenied
from django.db import IntegrityError
from django.http import Http404
from django.conf import settings
from rest_framework.exceptions import NotFound, PermissionDenied as DRFPermissionDenied
import logging
import traceback

logger = logging.getLogger(__name__)


class APIError(Exception):
    """Custom API error exception"""
    def __init__(self, message, status_code=400, error_code=None, details=None, field=None):
        self.message = message
        self.status_code = status_code
        self.error_code = error_code
        self.details = details
        self.field = field
        super().__init__(self.message)


def error_response(message, status_code=400, error_code=None, details=None, field=None):
    """
    Create a standardized error response.
    
    Args:
        message: Human-readable error message
        status_code: HTTP status code (default: 400)
        error_code: Machine-readable error code (optional)
        details: Additional error details (optional)
        field: Field name if error is related to a specific field (optional)
    
    Returns:
        Response object with error format
    """
    response_data = {
        'success': False,
        'error': {
            'message': message,
            'code': error_code or f'ERROR_{status_code}',
        }
    }
    
    if field:
        response_data['error']['field'] = field
    
    if details:
        response_data['error']['details'] = details
    
    return Response(response_data, status=status_code)


def success_response(data=None, message=None, status_code=200):
    """
    Create a standardized success response.
    
    Args:
        data: Response data (optional)
        message: Success message (optional)
        status_code: HTTP status code (default: 200)
    
    Returns:
        Response object with success format
    """
    response_data = {
        'success': True,
    }
    
    if message:
        response_data['message'] = message
    
    if data is not None:
        response_data['data'] = data
    
    return Response(response_data, status=status_code)


def handle_exception(func):
    """
    Decorator to handle exceptions in API views.
    """
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except APIError as e:
            logger.error(f"API Error: {e.message}", exc_info=True)
            return error_response(
                message=e.message,
                status_code=e.status_code,
                error_code=e.error_code,
                details=e.details,
                field=e.field
            )
        except ValidationError as e:
            logger.error(f"Validation Error: {e}", exc_info=True)
            error_details = e.message_dict if hasattr(e, 'message_dict') else {'non_field_errors': [str(e)]}
            return error_response(
                message="Validation failed. Please check your input.",
                status_code=status.HTTP_400_BAD_REQUEST,
                error_code='VALIDATION_ERROR',
                details=error_details
            )
        except (ObjectDoesNotExist, Http404, NotFound) as e:
            logger.warning(f"Not Found: {e}")
            return error_response(
                message="The requested resource was not found.",
                status_code=status.HTTP_404_NOT_FOUND,
                error_code='NOT_FOUND',
                details=str(e)
            )
        except (PermissionDenied, DRFPermissionDenied) as e:
            logger.warning(f"Permission Denied: {e}")
            return error_response(
                message="You do not have permission to perform this action.",
                status_code=status.HTTP_403_FORBIDDEN,
                error_code='PERMISSION_DENIED',
                details=str(e)
            )
        except IntegrityError as e:
            logger.error(f"Integrity Error: {e}", exc_info=True)
            error_msg = "Data integrity error."
            if 'UNIQUE constraint' in str(e) or 'duplicate key' in str(e).lower():
                error_msg = "This record already exists. Please use a different value."
            elif 'FOREIGN KEY constraint' in str(e):
                error_msg = "Invalid reference. The related resource does not exist."
            return error_response(
                message=error_msg,
                status_code=status.HTTP_409_CONFLICT,
                error_code='INTEGRITY_ERROR',
                details=str(e) if settings.DEBUG else None
            )
        except ValueError as e:
            logger.error(f"Value Error: {e}", exc_info=True)
            return error_response(
                message=f"Invalid value provided: {str(e)}",
                status_code=status.HTTP_400_BAD_REQUEST,
                error_code='INVALID_VALUE',
                details=str(e)
            )
        except KeyError as e:
            logger.error(f"Key Error: {e}", exc_info=True)
            return error_response(
                message=f"Missing required field: {str(e)}",
                status_code=status.HTTP_400_BAD_REQUEST,
                error_code='MISSING_FIELD',
                field=str(e)
            )
        except Exception as e:
            logger.error(f"Unexpected Error: {str(e)}\n{traceback.format_exc()}", exc_info=True)
            return error_response(
                message="An unexpected error occurred. Please try again later.",
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                error_code='INTERNAL_SERVER_ERROR',
                details=str(e) if settings.DEBUG else None
            )
    return wrapper


# Common error messages
ERROR_MESSAGES = {
    'REQUIRED_FIELD': 'This field is required',
    'INVALID_CREDENTIALS': 'Invalid credentials provided',
    'UNAUTHORIZED': 'Authentication required',
    'FORBIDDEN': 'You do not have permission to perform this action',
    'NOT_FOUND': 'The requested resource was not found',
    'ALREADY_EXISTS': 'This resource already exists',
    'INVALID_FORMAT': 'Invalid data format',
    'EXPIRED': 'This resource has expired',
    'RATE_LIMIT': 'Too many requests. Please try again later',
    'VALIDATION_ERROR': 'Validation failed',
    'SERVER_ERROR': 'An internal server error occurred',
    'INVALID_PHONE': 'Invalid phone number format',
    'INVALID_EMAIL': 'Invalid email format',
    'OTP_EXPIRED': 'OTP has expired. Please request a new one',
    'OTP_INVALID': 'Invalid OTP code',
    'OTP_NOT_FOUND': 'OTP not found. Please request a new one',
    'VERIFICATION_REQUIRED': 'Phone number or email must be verified',
    'ALREADY_VERIFIED': 'This account is already verified',
    'INVALID_TOKEN': 'Invalid or expired token',
    'FILE_TOO_LARGE': 'File size exceeds maximum allowed size',
    'INVALID_FILE_TYPE': 'Invalid file type. Only allowed types are accepted',
    'INSUFFICIENT_PERMISSIONS': 'You do not have sufficient permissions',
    'RATE_LIMIT_EXCEEDED': 'Rate limit exceeded. Please try again later',
}


def validate_required_fields(data, required_fields):
    """
    Validate that all required fields are present in the data.
    
    Args:
        data: Dictionary of data to validate
        required_fields: List of required field names
    
    Returns:
        tuple: (is_valid, missing_field) - (True, None) if valid, (False, field_name) if invalid
    """
    for field in required_fields:
        if field not in data or data[field] is None or data[field] == '':
            return False, field
    return True, None


def validate_phone(phone):
    """
    Validate phone number format.
    
    Args:
        phone: Phone number string
    
    Returns:
        tuple: (is_valid, error_message)
    """
    if not phone:
        return False, "Phone number is required"
    if len(phone) < 10:
        return False, "Phone number must be at least 10 digits"
    if not phone.replace('+', '').replace('-', '').replace(' ', '').isdigit():
        return False, "Phone number must contain only digits and formatting characters"
    return True, None


def validate_email(email):
    """
    Validate email format.
    
    Args:
        email: Email string
    
    Returns:
        tuple: (is_valid, error_message)
    """
    if not email:
        return False, "Email is required"
    if '@' not in email or '.' not in email.split('@')[1]:
        return False, "Invalid email format"
    return True, None

