# Complete API Documentation

## Table of Contents

1. [Introduction](#introduction)
2. [Getting Started](#getting-started)
3. [Authentication](#authentication)
4. [Data Models & Types](#data-models--types)
5. [API Endpoints](#api-endpoints)
6. [Request/Response Examples](#requestresponse-examples)
7. [Error Handling](#error-handling)
8. [Best Practices](#best-practices)

---

## Introduction

This is a comprehensive REST API built with Django REST Framework that powers a community marketplace platform. The API supports:

- **User Management**: Registration, authentication, profiles, guest users
- **Listings**: Multiple types (accommodation, business, vehicle hire, jobs, auctions, house rentals, etc.)
- **Events**: Event creation, registration, and management
- **Blog Posts**: Content creation with trending algorithms
- **Notifications**: Enhanced notification system with multiple channels
- **Messaging**: User-to-user messaging
- **Advertisements**: Targeted advertising system
- **Payments**: Payment configuration for various services
- **Agent System**: Certified agent management

### Base URL

**Production:**
```
http://community.techinn.online/api/
```

**Local Development:**
```
http://127.0.0.1:8000/api/
```

> **Important Notes for Local Development:**
> - Make sure your Django development server is running with `python manage.py runserver`
> - The server runs on **HTTP** (not HTTPS) by default at `http://127.0.0.1:8000/`
> - If you see "HTTPS" errors, make sure you're using `http://` (not `https://`) in your browser
> - If your browser is forcing HTTPS, you may need to clear HSTS cache (see troubleshooting below)

#### Troubleshooting Local Development Access

If you're getting errors about HTTPS when trying to access the local server:

1. **Make sure you're using HTTP (not HTTPS)**: Type `http://127.0.0.1:8000/api/` in your browser address bar (note the `http://`)

2. **Clear Browser HSTS Cache** (if browser keeps redirecting to HTTPS):
   - **Chrome/Edge**: 
     - Go to `chrome://net-internals/#hsts` (or `edge://net-internals/#hsts`)
     - In "Delete domain security policies", enter `127.0.0.1` and click "Delete"
     - Also delete `localhost` if present
   - **Firefox**: 
     - Close all Firefox windows
     - Delete the file `SiteSecurityServiceState.txt` from your profile folder
   - **After clearing**: Close and reopen your browser, then try accessing `http://127.0.0.1:8000/api/` again

3. **Try incognito/private mode**: This bypasses cached HSTS settings

### API Version

Current version: **v1** (implicit)

### Response Format

All responses are in JSON format.

---

## Getting Started

### Prerequisites

- HTTP client (Postman, cURL, or any HTTP library)
- API access credentials (if required)

### Authentication Methods

The API supports multiple authentication methods:

1. **Token Authentication** (DRF Token)
2. **JWT Authentication** (JSON Web Tokens)
3. **API Key Authentication** (X-API-KEY header)

### Making Your First Request

```bash
# Example: Get all active categories
curl -X GET http://your-domain.com/api/categories/
```

---

## Authentication

### Overview

The API provides multiple authentication mechanisms to suit different use cases:

- **Phone OTP**: Send OTP to phone number, verify to register/login
- **Email OTP**: Send OTP to email, verify to register/login
- **Email Registration**: Register with email and verify via link
- **Google OAuth**: Social authentication via Google
- **Guest Users**: Temporary users for browsing without registration
- **JWT Tokens**: Long-lived authentication tokens
- **API Keys**: For programmatic access

### Authentication Endpoints

#### 1. Send Phone OTP

**Endpoint**: `POST /api/auth/send-phone-otp/`

**Description**: Sends a 6-digit OTP code to the provided phone number.

**Request Body**:
```json
{
  "phone": "+263771234567",
  "purpose": "register"  // Options: "register", "login", "reset_password"
}
```

**Response** (Success):
```json
{
  "success": true,
  "message": "OTP sent successfully",
  "data": {
    "phone": "+263771234567",
    "expires_in": 600  // seconds
  }
}
```

**Response** (Error):
```json
{
  "success": false,
  "error": "Invalid phone number format",
  "code": "INVALID_PHONE"
}
```

---

#### 2. Verify Phone OTP

**Endpoint**: `POST /api/auth/verify-phone-otp/`

**Description**: Verifies the OTP code sent to phone number.

**Request Body**:
```json
{
  "phone": "+263771234567",
  "otp_code": "123456",
  "purpose": "register"
}
```

**Response** (Success):
```json
{
  "success": true,
  "message": "OTP verified successfully",
  "data": {
    "phone": "+263771234567",
    "is_verified": true
  }
}
```

---

#### 3. Send Email OTP

**Endpoint**: `POST /api/auth/send-email-otp/`

**Description**: Sends a 6-digit OTP code to the provided email address.

**Request Body**:
```json
{
  "email": "user@example.com",
  "purpose": "register"
}
```

**Response**: Similar to phone OTP response

---

#### 4. Verify Email OTP

**Endpoint**: `POST /api/auth/verify-email-otp/`

**Description**: Verifies the OTP code sent to email.

**Request Body**:
```json
{
  "email": "user@example.com",
  "otp_code": "123456",
  "purpose": "register"
}
```

---

#### 5. Register User (Phone)

**Endpoint**: `POST /api/auth/register/`

**Description**: Registers a new user after phone OTP verification.

**Request Body**:
```json
{
  "phone": "+263771234567",
  "otp_code": "123456",
  "username": "johndoe",
  "first_name": "John",
  "last_name": "Doe",
  "password": "securepassword123",
  "email": "john@example.com"  // Optional
}
```

**Response** (Success):
```json
{
  "success": true,
  "message": "User registered successfully",
  "data": {
    "user": {
      "id": "uuid-here",
      "username": "johndoe",
      "phone": "+263771234567",
      "email": "john@example.com",
      "is_phone_verified": true,
      "is_email_verified": false,
      "user_type": "registered"
    },
    "token": "auth-token-here"  // DRF Token
  }
}
```

---

#### 6. Register User (Email)

**Endpoint**: `POST /api/auth/register-email/`

**Description**: Registers a new user with email (verification link sent).

**Request Body**:
```json
{
  "email": "user@example.com",
  "username": "johndoe",
  "first_name": "John",
  "last_name": "Doe",
  "password": "securepassword123"
}
```

**Response**: Returns user object and verification email sent confirmation.

---

#### 7. Verify Email Link

**Endpoint**: `GET /api/auth/verify-email/<token>/`

**Description**: Verifies email address via link sent to user's email.

**URL Parameters**:
- `token`: Verification token from email

**Response**: HTML page confirming verification

---

#### 8. Create Guest User

**Endpoint**: `POST /api/auth/guest/`

**Description**: Creates a temporary guest user for browsing without registration.

**Request Body**:
```json
{
  "device_id": "unique-device-id-123"  // Optional
}
```

**Response**:
```json
{
  "success": true,
  "data": {
    "user": {
      "id": "uuid-here",
      "guest_id": "guest_abc123...",
      "user_type": "guest",
      "device_id": "unique-device-id-123"
    },
    "token": "auth-token-here"
  }
}
```

---

#### 9. Login User

**Endpoint**: `POST /api/auth/login/`

**Description**: Authenticates user with username/email/phone and password.

**Request Body**:
```json
{
  "username": "johndoe",  // Can be username, email, or phone
  "password": "securepassword123"
}
```

**Response**:
```json
{
  "success": true,
  "data": {
    "user": { /* user object */ },
    "token": "auth-token-here"
  }
}
```

---

#### 10. Google OAuth Login

**Endpoint**: `GET /api/auth/google/login/`

**Description**: Initiates Google OAuth flow. Redirects to Google login page.

**Response**: Redirects to Google OAuth consent screen

---

#### 11. JWT Token Obtain

**Endpoint**: `POST /api/token/`

**Description**: Obtains JWT access and refresh tokens.

**Request Body**:
```json
{
  "username": "johndoe",
  "password": "securepassword123"
}
```

**Response**:
```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

---

#### 12. JWT Token Refresh

**Endpoint**: `POST /api/token/refresh/`

**Description**: Refreshes JWT access token using refresh token.

**Request Body**:
```json
{
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

**Response**:
```json
{
  "access": "new-access-token-here"
}
```

---

### Using Authentication Tokens

Once you have a token, include it in your requests:

**Header Method** (Recommended):
```http
Authorization: Token your-token-here
```

**For JWT**:
```http
Authorization: Bearer your-jwt-token-here
```

**For API Key**:
```http
X-API-KEY: your-api-key-here
```

---

## Data Models & Types

This section describes all data models, their fields, data types, and constraints.

---

### User Model

**Model Name**: `User`  
**Base**: Django AbstractUser  
**Primary Key**: UUID

#### Fields

| Field Name | Type | Required | Description | Constraints |
|------------|------|----------|-------------|-------------|
| `id` | UUID | Auto | Unique identifier | Primary Key |
| `username` | String | Yes | Username (unique) | Max 150 chars |
| `email` | Email | Optional | Email address | Unique if provided |
| `first_name` | String | Optional | First name | Max 150 chars |
| `last_name` | String | Optional | Last name | Max 150 chars |
| `phone` | String | Optional | Phone number | Unique, max 20 chars |
| `user_type` | Choice | Yes | User type | Options: "registered", "guest", "business", "admin" |
| `is_verified` | Boolean | Auto | Overall verification status | Default: false |
| `is_phone_verified` | Boolean | Auto | Phone verification status | Default: false |
| `is_email_verified` | Boolean | Auto | Email verification status | Default: false |
| `profile_picture` | Image | Optional | Profile picture | Upload to "profiles/" |
| `bio` | Text | Optional | User biography | Unlimited length |
| `date_of_birth` | Date | Optional | Date of birth | Format: YYYY-MM-DD |
| `gender` | Choice | Optional | Gender | Options: "male", "female", "other" |
| `location` | ForeignKey | Optional | Location reference | References Location model |
| `address` | Text | Optional | Physical address | Unlimited length |
| `latitude` | Decimal | Optional | GPS latitude | Max 9 digits, 6 decimal places |
| `longitude` | Decimal | Optional | GPS longitude | Max 9 digits, 6 decimal places |
| `guest_id` | String | Auto | Guest user identifier | Auto-generated for guests |
| `device_id` | String | Optional | Device identifier | Max 100 chars |
| `business_name` | String | Optional | Business name | Max 200 chars |
| `business_type` | String | Optional | Type of business | Max 100 chars |
| `business_license` | String | Optional | Business license number | Max 100 chars |
| `is_business_verified` | Boolean | Auto | Business verification | Default: false |
| `is_agent` | Boolean | Auto | Is user an agent | Default: false |
| `is_agent_certified` | Boolean | Auto | Agent certification status | Default: false |
| `agent_discoverable` | Boolean | Auto | Agent discoverable in search | Default: true |
| `agent_license_number` | String | Optional | Agent license number | Max 100 chars |
| `agent_application_status` | Choice | Auto | Agent application status | Options: "not_applied", "pending", "approved", "rejected" |
| `show_verified_badge` | Boolean | Auto | Show verified badge | Default: false |
| `preferences` | JSON | Optional | User preferences | Default: {} |
| `social_links` | JSON | Optional | Social media links | Default: {} |
| `credit_balance` | Decimal | Auto | Account credit balance | Default: 0.00, 12 digits, 2 decimals |
| `registration_date` | DateTime | Auto | Registration timestamp | Auto-set on creation |
| `last_login_ip` | IPAddress | Auto | Last login IP address | IPv4 or IPv6 |
| `last_seen` | DateTime | Auto | Last activity timestamp | Auto-updated |
| `is_active_in_community` | Boolean | Auto | Active in community | Default: true |
| `fcm_token` | String | Optional | Firebase Cloud Messaging token | Max 255 chars |

#### User Type Choices

- `registered`: Standard registered user
- `guest`: Temporary guest user
- `business`: Business owner account
- `admin`: Administrator account

---

### Location Model

**Model Name**: `Location`  
**Primary Key**: Auto-increment Integer

#### Fields

| Field Name | Type | Required | Description |
|------------|------|----------|-------------|
| `id` | Integer | Auto | Primary key |
| `name` | String | Yes | Location name | Max 100 chars |
| `code` | String | Yes | Location code (unique) | Max 10 chars, unique |
| `latitude` | Decimal | Optional | GPS latitude | Max 9 digits, 6 decimals |
| `longitude` | Decimal | Optional | GPS longitude | Max 9 digits, 6 decimals |
| `address` | Text | Optional | Full address | Unlimited |
| `city` | String | Optional | City name | Max 100 chars |
| `state` | String | Optional | State/Province | Max 100 chars |
| `country` | String | Optional | Country name | Max 100 chars |
| `postal_code` | String | Optional | Postal/ZIP code | Max 20 chars |
| `is_active` | Boolean | Auto | Active status | Default: true |
| `created_at` | DateTime | Auto | Creation timestamp | Auto-set |

---

### Category Models

The API has multiple category types for different content:

1. **Category** (General)
2. **BlogCategory** (Blog posts)
3. **BusinessCategory** (Business listings)
4. **JobCategory** (Job listings)
5. **PropertyCategory** (Property listings)
6. **AuctionCategory** (Auction listings)
7. **SportsCategory** (Sports events)
8. **PostCategory** (Discussion posts)
9. **EventCategory** (General events)
10. **ListingCategory** (General listings)
11. **VehicleCategory** (Vehicle specifications)

#### Common Category Fields

| Field Name | Type | Required | Description |
|------------|------|----------|-------------|
| `id` | Integer | Auto | Primary key |
| `name` | String | Yes | Category name | Max 100 chars, unique |
| `description` | Text | Optional | Category description | Unlimited |
| `icon` | String | Optional | Icon name (Ionicons) | Max 50 chars |
| `color` | String | Optional | Hex color code | Max 7 chars, default varies |
| `is_active` | Boolean | Auto | Active status | Default: true |
| `created_at` | DateTime | Auto | Creation timestamp | Auto-set |

---

### Listing Model

**Model Name**: `Listing`  
**Primary Key**: UUID

#### Fields

| Field Name | Type | Required | Description |
|------------|------|----------|-------------|
| `id` | UUID | Auto | Primary key |
| `user` | ForeignKey | Yes | Listing owner | References User |
| `agent` | ForeignKey | Optional | Certified agent | References User (certified only) |
| `category` | ForeignKey | Optional | General category | References Category |
| `business_category` | ForeignKey | Optional | Business category | References BusinessCategory |
| `listing_type` | Choice | Yes | Type of listing | See choices below |
| `title` | String | Yes | Listing title | Max 200 chars |
| `description` | Text | Yes | Full description | Unlimited |
| `price` | Decimal | Optional | Price | Max 12 digits, 2 decimals |
| `currency` | String | Auto | Currency code | Default: "USD", max 3 chars |
| `location` | ForeignKey | Optional | Location reference | References Location |
| `address` | Text | Optional | Physical address | Unlimited |
| `latitude` | Decimal | Optional | GPS latitude | Max 9 digits, 6 decimals |
| `longitude` | Decimal | Optional | GPS longitude | Max 9 digits, 6 decimals |
| `contact_phone` | String | Optional | Contact phone | Max 20 chars |
| `contact_email` | Email | Optional | Contact email | Valid email format |
| `contact_name` | String | Optional | Contact person name | Max 100 chars |
| `images` | JSON Array | Optional | Image URLs | Array of strings |
| `videos` | JSON Array | Optional | Video URLs | Array of strings |
| `featured_image` | Image | Optional | Featured image | Upload to "listings/" |
| `sub_images` | JSON Array | Optional | Additional images | Array of strings |
| `rating` | Decimal | Auto | Average rating | Max 3 digits, 1 decimal |
| `badge` | String | Optional | Badge text | Max 20 chars |
| `attributes` | JSON Object | Optional | Flexible attributes | Key-value pairs |
| `bedrooms` | Integer | Optional | Number of bedrooms | Positive integer |
| `bathrooms` | Integer | Optional | Number of bathrooms | Positive integer |
| `area` | String | Optional | Area/size | Max 50 chars |
| `furnished` | Boolean | Auto | Is furnished | Default: false |
| `parking` | Boolean | Auto | Has parking | Default: false |
| `garden` | Boolean | Auto | Has garden | Default: false |
| `security` | Boolean | Auto | Has security | Default: false |
| `wifi` | Boolean | Auto | Has WiFi | Default: false |
| `air_conditioning` | Boolean | Auto | Has AC | Default: false |
| `status` | Choice | Auto | Listing status | See choices below |
| `is_featured` | Boolean | Auto | Featured listing | Default: false |
| `is_verified` | Boolean | Auto | Verified listing | Default: false |
| `approved` | Boolean | Auto | Admin approved | Default: false |
| `views_count` | Integer | Auto | View count | Default: 0 |
| `likes_count` | Integer | Auto | Like count | Default: 0 |
| `reviews_count` | Integer | Auto | Review count | Default: 0 |
| `rated_by` | JSON Array | Auto | User IDs who rated | Array of UUIDs |
| `created_at` | DateTime | Auto | Creation timestamp | Auto-set |
| `updated_at` | DateTime | Auto | Last update timestamp | Auto-updated |
| `expires_at` | DateTime | Optional | Expiration date | Nullable |

#### Listing Type Choices

- `accommodation`: Accommodation listing
- `business`: Business listing
- `vehicle_hire`: Vehicle hire service
- `job`: Job posting
- `car_sale`: Car for sale
- `house_sale`: House for sale
- `house_rent`: House for rent
- `auction`: Auction item
- `swap`: Swap/trade item
- `exchange`: Exchange item
- `other`: Other type

#### Listing Status Choices

- `active`: Active listing
- `inactive`: Inactive listing
- `sold`: Item sold
- `rented`: Item rented
- `expired`: Listing expired
- `pending`: Pending approval

---

### House Rental Model

**Model Name**: `HouseRental`  
**Primary Key**: Auto-increment Integer  
**Description**: Separate model for house rental listings with detailed property features.

#### Fields

| Field Name | Type | Required | Description |
|------------|------|----------|-------------|
| `id` | Integer | Auto | Primary key |
| `user` | ForeignKey | Yes | Listing owner | References User |
| `agent` | ForeignKey | Optional | Certified agent | References User (certified only) |
| `title` | String | Yes | Listing title | Max 200 chars |
| `description` | Text | Yes | Full description | Unlimited |
| `price` | Decimal | Yes | Monthly rent | Max 12 digits, 2 decimals |
| `currency` | String | Auto | Currency code | Default: "USD" |
| `address` | String | Yes | Property address | Max 300 chars |
| `location` | String | Optional | Location name | Max 200 chars |
| `latitude` | Float | Optional | GPS latitude | Float value |
| `longitude` | Float | Optional | GPS longitude | Float value |
| `contact_phone` | String | Optional | Contact phone | Max 20 chars |
| `contact_email` | Email | Optional | Contact email | Valid email |
| `contact_name` | String | Optional | Contact person | Max 100 chars |
| `featured_image` | Image | Optional | Featured image | Upload to "house_rentals/" |
| `images` | JSON Array | Optional | Additional images | Array of image URLs |
| `bedrooms` | Integer | Yes | Number of bedrooms | Positive integer |
| `bathrooms` | Integer | Yes | Number of bathrooms | Positive integer |
| `area` | String | Optional | Area/size | Max 50 chars |
| `furnished` | Boolean | Auto | Is furnished | Default: false |
| `parking` | Boolean | Auto | Has parking | Default: false |
| `garden` | Boolean | Auto | Has garden | Default: false |
| `security` | Boolean | Auto | Has security | Default: false |
| `wifi` | Boolean | Auto | Has WiFi | Default: false |
| `air_conditioning` | Boolean | Auto | Has AC | Default: false |
| `water` | Boolean | Auto | Has water supply | Default: false |
| `electricity` | Boolean | Auto | Has electricity | Default: false |
| `durawall` | Boolean | Auto | Has durawall | Default: false |
| `ceiling` | Boolean | Auto | Has ceiling | Default: false |
| `painted` | Boolean | Auto | Is painted | Default: false |
| `tiled` | Boolean | Auto | Is tiled | Default: false |
| `status` | Choice | Auto | Listing status | Options: "available", "rented", "pending" |
| `approved` | Boolean | Auto | Admin approved | Default: false |
| `views_count` | Integer | Auto | View count | Default: 0 |
| `likes_count` | Integer | Auto | Like count | Default: 0 |
| `rating` | Decimal | Auto | Average rating | Max 3 digits, 1 decimal |
| `reviews_count` | Integer | Auto | Review count | Default: 0 |
| `rated_by` | JSON Array | Auto | User IDs who rated | Array of user IDs |
| `liked_by` | JSON Array | Auto | User IDs who liked | Array of user IDs |
| `created_at` | DateTime | Auto | Creation timestamp | Auto-set |
| `updated_at` | DateTime | Auto | Last update | Auto-updated |
| `expires_at` | DateTime | Optional | Expiration date | Nullable |

---

### Auction Model

**Model Name**: `Auction`  
**Primary Key**: Auto-increment Integer  
**Description**: Separate model for auction listings with bidding functionality.

#### Fields

| Field Name | Type | Required | Description |
|------------|------|----------|-------------|
| `id` | Integer | Auto | Primary key |
| `user` | ForeignKey | Yes | Auction creator | References User |
| `agent` | ForeignKey | Optional | Certified agent | References User (certified only) |
| `title` | String | Yes | Auction title | Max 200 chars |
| `description` | Text | Yes | Full description | Unlimited |
| `starting_price` | Decimal | Yes | Starting bid price | Max 12 digits, 2 decimals |
| `current_bid` | Decimal | Auto | Current highest bid | Max 12 digits, 2 decimals |
| `currency` | String | Auto | Currency code | Default: "USD" |
| `address` | String | Optional | Pickup address | Max 300 chars |
| `location` | String | Optional | Location name | Max 200 chars |
| `latitude` | Float | Optional | GPS latitude | Float value |
| `longitude` | Float | Optional | GPS longitude | Float value |
| `contact_phone` | String | Optional | Contact phone | Max 20 chars |
| `contact_email` | Email | Optional | Contact email | Valid email |
| `contact_name` | String | Optional | Contact person | Max 100 chars |
| `featured_image` | Image | Optional | Featured image | Upload to "auctions/" |
| `images` | JSON Array | Optional | Additional images | Array of image URLs |
| `category` | ForeignKey | Optional | Auction category | References AuctionCategory |
| `condition` | Choice | Auto | Item condition | Options: "new", "like_new", "good", "fair", "poor" |
| `status` | Choice | Auto | Auction status | Options: "active", "ended", "cancelled" |
| `approved` | Boolean | Auto | Admin approved | Default: false |
| `start_time` | DateTime | Auto | Auction start | Auto-set on creation |
| `end_time` | DateTime | Yes | Auction end time | Required |
| `views_count` | Integer | Auto | View count | Default: 0 |
| `likes_count` | Integer | Auto | Like count | Default: 0 |
| `bids_count` | Integer | Auto | Bid count | Default: 0 |
| `created_at` | DateTime | Auto | Creation timestamp | Auto-set |
| `updated_at` | DateTime | Auto | Last update | Auto-updated |

---

### Vehicle Hire Model

**Model Name**: `VehicleHire`  
**Primary Key**: Auto-increment Integer  
**Description**: Separate model for vehicle hire/rental listings.

#### Fields

| Field Name | Type | Required | Description |
|------------|------|----------|-------------|
| `id` | Integer | Auto | Primary key |
| `user` | ForeignKey | Yes | Listing owner | References User |
| `agent` | ForeignKey | Optional | Certified agent | References User (certified only) |
| `title` | String | Yes | Listing title | Max 200 chars |
| `description` | Text | Yes | Full description | Unlimited |
| `price_per_day` | Decimal | Yes | Daily rental price | Max 10 digits, 2 decimals |
| `currency` | String | Auto | Currency code | Default: "USD" |
| `address` | String | Optional | Pickup address | Max 300 chars |
| `location` | String | Optional | Location name | Max 200 chars |
| `latitude` | Float | Optional | GPS latitude | Float value |
| `longitude` | Float | Optional | GPS longitude | Float value |
| `contact_phone` | String | Optional | Contact phone | Max 20 chars |
| `contact_email` | Email | Optional | Contact email | Valid email |
| `contact_name` | String | Optional | Contact person | Max 100 chars |
| `featured_image` | Image | Optional | Featured image | Upload to "vehicle_hires/" |
| `images` | JSON Array | Optional | Additional images | Array of image URLs |
| `make` | String | Yes | Vehicle make/brand | Max 100 chars |
| `model` | String | Yes | Vehicle model | Max 100 chars |
| `year` | Integer | Yes | Manufacturing year | Positive integer |
| `vehicle_type` | Choice | Auto | Vehicle type | Options: "car", "truck", "motorcycle", "bus", "van" |
| `fuel_type` | Choice | Auto | Fuel type | Options: "petrol", "diesel", "electric", "hybrid" |
| `transmission` | Choice | Auto | Transmission type | Options: "manual", "automatic" |
| `seats` | Integer | Auto | Number of seats | Default: 4, positive integer |
| `status` | Choice | Auto | Listing status | Options: "available", "hired", "maintenance" |
| `approved` | Boolean | Auto | Admin approved | Default: false |
| `views_count` | Integer | Auto | View count | Default: 0 |
| `likes_count` | Integer | Auto | Like count | Default: 0 |
| `rating` | Decimal | Auto | Average rating | Max 3 digits, 1 decimal |
| `reviews_count` | Integer | Auto | Review count | Default: 0 |
| `rated_by` | JSON Array | Auto | User IDs who rated | Array of user IDs |
| `created_at` | DateTime | Auto | Creation timestamp | Auto-set |
| `updated_at` | DateTime | Auto | Last update | Auto-updated |

---

### Job Model

**Model Name**: `Job`  
**Primary Key**: Auto-increment Integer  
**Description**: Separate model for job postings.

#### Fields

| Field Name | Type | Required | Description |
|------------|------|----------|-------------|
| `id` | Integer | Auto | Primary key |
| `user` | ForeignKey | Yes | Job poster | References User |
| `agent` | ForeignKey | Optional | Certified agent | References User (certified only) |
| `title` | String | Yes | Job title | Max 200 chars |
| `description` | Text | Yes | Job description | Unlimited |
| `requirements` | Text | Optional | Job requirements | Unlimited |
| `company` | String | Optional | Company name | Max 200 chars |
| `salary` | Decimal | Optional | Salary amount | Max 12 digits, 2 decimals |
| `currency` | String | Auto | Currency code | Default: "USD" |
| `address` | String | Optional | Job location address | Max 300 chars |
| `location` | String | Optional | Location name | Max 200 chars |
| `latitude` | Float | Optional | GPS latitude | Float value |
| `longitude` | Float | Optional | GPS longitude | Float value |
| `contact_phone` | String | Optional | Contact phone | Max 20 chars |
| `contact_email` | Email | Optional | Contact email | Valid email |
| `contact_name` | String | Optional | Contact person | Max 100 chars |
| `featured_image` | Image | Optional | Featured image | Upload to "jobs/" |
| `images` | JSON Array | Optional | Additional images | Array of image URLs |
| `job_type` | Choice | Auto | Employment type | Options: "full-time", "part-time", "contract", "temporary", "internship", "freelance" |
| `experience_level` | Choice | Auto | Required experience | Options: "entry", "mid", "senior", "executive", "intern" |
| `features` | JSON Array | Optional | Job features/benefits | Array of strings (e.g., ["Remote", "Benefits"]) |
| `job_icon` | String | Auto | Icon name | Default: "briefcase-outline" |
| `job_category_id` | Integer | Optional | Job category reference | References JobCategory |
| `status` | Choice | Auto | Job status | Options: "active", "filled", "closed", "expired" |
| `available` | Boolean | Auto | Job availability | Default: true |
| `approved` | Boolean | Auto | Admin approved | Default: false |
| `views_count` | Integer | Auto | View count | Default: 0 |
| `likes_count` | Integer | Auto | Like count | Default: 0 |
| `rating` | Decimal | Auto | Average rating | Max 3 digits, 1 decimal |
| `reviews_count` | Integer | Auto | Review count | Default: 0 |
| `rated_by` | JSON Array | Auto | User IDs who rated | Array of user IDs |
| `liked_by` | JSON Array | Auto | User IDs who liked | Array of user IDs |
| `created_at` | DateTime | Auto | Creation timestamp | Auto-set |
| `updated_at` | DateTime | Auto | Last update | Auto-updated |
| `expires_at` | DateTime | Optional | Expiration date | Nullable |

---

### Event Model

**Model Name**: `Event`  
**Primary Key**: UUID  
**Description**: Model for community events.

#### Fields

| Field Name | Type | Required | Description |
|------------|------|----------|-------------|
| `id` | UUID | Auto | Primary key |
| `organizer` | ForeignKey | Yes | Event organizer | References User |
| `title` | String | Yes | Event title | Max 200 chars |
| `description` | Text | Yes | Event description | Unlimited |
| `event_type` | Choice | Yes | Event type | See choices below |
| `category` | ForeignKey | Optional | Event category | References Category |
| `event_date` | DateTime | Yes | Event start date/time | Required |
| `end_date` | DateTime | Optional | Event end date/time | Nullable |
| `is_recurring` | Boolean | Auto | Is recurring event | Default: false |
| `recurrence_pattern` | String | Optional | Recurrence pattern | Max 50 chars |
| `location` | ForeignKey | Optional | Location reference | References Location |
| `venue_name` | String | Optional | Venue name | Max 200 chars |
| `address` | Text | Yes | Event address | Required |
| `latitude` | Decimal | Optional | GPS latitude | Max 9 digits, 6 decimals |
| `longitude` | Decimal | Optional | GPS longitude | Max 9 digits, 6 decimals |
| `max_participants` | Integer | Optional | Maximum participants | Positive integer |
| `current_participants` | Integer | Auto | Current participants | Default: 0 |
| `entry_fee` | Decimal | Optional | Entry fee | Max 10 digits, 2 decimals |
| `currency` | String | Auto | Currency code | Default: "USD" |
| `images` | JSON Array | Optional | Event images | Array of image URLs |
| `contact_phone` | String | Optional | Contact phone | Max 20 chars |
| `contact_email` | Email | Optional | Contact email | Valid email |
| `status` | Choice | Auto | Event status | Options: "draft", "active", "cancelled", "completed" |
| `is_published` | Boolean | Auto | Is published | Default: false |
| `is_featured` | Boolean | Auto | Is featured | Default: false |
| `is_verified` | Boolean | Auto | Is verified | Default: false |
| `is_reported` | Boolean | Auto | Is reported | Default: false |
| `views_count` | Integer | Auto | View count | Default: 0 |
| `likes_count` | Integer | Auto | Like count | Default: 0 |
| `attendees_count` | Integer | Auto | Attendee count | Default: 0 |
| `cover_image` | Image | Optional | Cover image | Upload to "event_covers/" |
| `created_at` | DateTime | Auto | Creation timestamp | Auto-set |
| `updated_at` | DateTime | Auto | Last update | Auto-updated |

#### Event Type Choices

- `sports`: Sports event
- `soccer`: Soccer match
- `pool`: Pool game
- `games`: Games event
- `meeting`: Meeting
- `social`: Social gathering
- `educational`: Educational event
- `business`: Business event
- `other`: Other type

---

### Blog Post Model

**Model Name**: `BlogPost`  
**Primary Key**: UUID  
**Description**: Model for blog posts with trending algorithm.

#### Fields

| Field Name | Type | Required | Description |
|------------|------|----------|-------------|
| `id` | UUID | Auto | Primary key |
| `author` | ForeignKey | Yes | Post author | References User |
| `category` | ForeignKey | Yes | Blog category | References BlogCategory |
| `title` | String | Yes | Post title | Max 200 chars |
| `slug` | Slug | Auto | URL slug | Auto-generated, unique |
| `content` | Text | Yes | Post content | Unlimited |
| `excerpt` | Text | Optional | Short excerpt | Unlimited |
| `featured_image` | String | Optional | Featured image URL | Max 500 chars |
| `images` | JSON Array | Optional | Additional images | Array of image URLs |
| `read_time` | String | Optional | Estimated read time | Max 20 chars |
| `institution` | String | Optional | Institution name | Max 200 chars |
| `meta_description` | String | Optional | SEO meta description | Max 160 chars |
| `tags` | JSON Array | Optional | Post tags | Array of strings |
| `is_published` | Boolean | Auto | Is published | Default: false |
| `is_featured` | Boolean | Auto | Is featured | Default: false |
| `views_count` | Integer | Auto | View count | Default: 0 |
| `likes_count` | Integer | Auto | Like count | Default: 0 |
| `comments_count` | Integer | Auto | Comment count | Default: 0 |
| `attributes` | JSON Object | Optional | Flexible attributes | Key-value pairs |
| `trending_score` | Float | Auto | Trending score | Default: 0.0 |
| `recent_activity_score` | Float | Auto | Recent activity score | Default: 0.0 |
| `last_activity_at` | DateTime | Optional | Last activity timestamp | Nullable |
| `is_trending` | Boolean | Auto | Is trending | Default: false |
| `created_at` | DateTime | Auto | Creation timestamp | Auto-set |
| `updated_at` | DateTime | Auto | Last update | Auto-updated |
| `published_at` | DateTime | Optional | Publication date | Nullable |

---

### Comment Model

**Model Name**: `Comment`  
**Primary Key**: UUID  
**Description**: Model for comments on various content types.

#### Fields

| Field Name | Type | Required | Description |
|------------|------|----------|-------------|
| `id` | UUID | Auto | Primary key |
| `user` | ForeignKey | Yes | Comment author | References User |
| `content_type` | Choice | Yes | Content type | Options: "listing", "event", "blog", "discussion" |
| `object_id` | UUID | Yes | Related object ID | UUID of related object |
| `content` | Text | Yes | Comment text | Unlimited |
| `image` | Image | Optional | Comment image | Upload to "comment_images/" |
| `parent` | ForeignKey | Optional | Parent comment (reply) | References Comment (self) |
| `likes_count` | Integer | Auto | Like count | Default: 0 |
| `attributes` | JSON Object | Optional | Flexible attributes | Key-value pairs |
| `is_approved` | Boolean | Auto | Is approved | Default: true |
| `created_at` | DateTime | Auto | Creation timestamp | Auto-set |
| `updated_at` | DateTime | Auto | Last update | Auto-updated |

---

### Enhanced Notification Model

**Model Name**: `EnhancedNotification`  
**Primary Key**: UUID  
**Description**: Enhanced notification system with multiple channels.

#### Fields

| Field Name | Type | Required | Description |
|------------|------|----------|-------------|
| `id` | UUID | Auto | Primary key |
| `recipient` | ForeignKey | Yes | Notification recipient | References User |
| `sender` | ForeignKey | Optional | Notification sender | References User (nullable) |
| `notification_type` | Choice | Yes | Notification type | See choices below |
| `title` | String | Yes | Notification title | Max 200 chars |
| `message` | Text | Yes | Notification message | Unlimited |
| `priority` | Choice | Auto | Priority level | Options: "low", "normal", "high", "urgent" |
| `content_type` | String | Optional | Related content type | Max 20 chars |
| `object_id` | UUID | Optional | Related object ID | UUID |
| `action_url` | URL | Optional | Action URL | Valid URL |
| `metadata` | JSON Object | Optional | Additional data | Key-value pairs |
| `is_read` | Boolean | Auto | Is read | Default: false |
| `read_at` | DateTime | Optional | Read timestamp | Nullable |
| `push_sent` | Boolean | Auto | Push notification sent | Default: false |
| `email_sent` | Boolean | Auto | Email sent | Default: false |
| `sms_sent` | Boolean | Auto | SMS sent | Default: false |
| `in_app_delivered` | Boolean | Auto | In-app delivered | Default: true |
| `firebase_message_id` | String | Optional | Firebase message ID | Max 200 chars |
| `firebase_topic` | String | Optional | Firebase topic | Max 100 chars |
| `scheduled_at` | DateTime | Optional | Scheduled send time | Nullable |
| `expires_at` | DateTime | Optional | Expiration time | Nullable |
| `created_at` | DateTime | Auto | Creation timestamp | Auto-set |

#### Notification Type Choices

- `like`: Someone liked your content
- `follow`: Someone followed you
- `comment`: New comment on your content
- `reply`: Reply to your comment
- `share`: Someone shared your content
- `listing_interest`: Interest in your listing
- `event_registration`: New event registration
- `event_reminder`: Event reminder
- `blog_published`: Your blog was published
- `discussion_reply`: Reply to your discussion
- `verification`: Account verification
- `payment`: Payment notification
- `delivery_update`: Delivery status update
- `donation_received`: Donation received
- `donation_goal`: Donation goal reached
- `content_approved`: Content approved
- `content_rejected`: Content rejected
- `warning`: Account warning
- `suspension`: Account suspended
- `agent_assigned`: Assigned to handle listing
- `job_approved`: Job posting approved
- `promotion`: Promotional offer
- `featured`: Content featured
- `achievement`: Achievement unlocked

---

## API Endpoints

This section documents all available API endpoints organized by resource type.

### Endpoint Conventions

- **Base URL**: `/api/`
- **HTTP Methods**: GET (retrieve), POST (create), PUT/PATCH (update), DELETE (remove)
- **Authentication**: Most endpoints require authentication (see [Authentication](#authentication))
- **Pagination**: List endpoints support `?page=1&page_size=20`
- **Filtering**: Many endpoints support query parameters for filtering

---

### User Endpoints

#### Get Current User

**Endpoint**: `GET /api/users/me/`  
**Authentication**: Required  
**Description**: Get the currently authenticated user's profile.

**Response**:
```json
{
  "id": "uuid-here",
  "username": "johndoe",
  "email": "john@example.com",
  "first_name": "John",
  "last_name": "Doe",
  "phone": "+263771234567",
  "user_type": "registered",
  "is_verified": true,
  "is_phone_verified": true,
  "is_email_verified": true,
  "profile_picture": "/media/profiles/image.jpg",
  "bio": "User biography",
  "location": 1,
  "credit_balance": "0.00",
  "registration_date": "2024-01-15T10:30:00Z"
}
```

#### List Users

**Endpoint**: `GET /api/users/`  
**Authentication**: Required  
**Query Parameters**:
- `search`: Search by username, email, or name
- `user_type`: Filter by user type
- `is_verified`: Filter by verification status

#### Get User by ID

**Endpoint**: `GET /api/users/{id}/`  
**Authentication**: Required

#### Update User

**Endpoint**: `PATCH /api/users/{id}/` or `PUT /api/users/{id}/`  
**Authentication**: Required (own profile or admin)

**Request Body** (example):
```json
{
  "first_name": "John",
  "last_name": "Doe",
  "bio": "Updated biography",
  "profile_picture": "image-file"
}
```

---

### Listing Endpoints

#### List Listings

**Endpoint**: `GET /api/listings/`  
**Authentication**: Optional  
**Query Parameters**:
- `listing_type`: Filter by type (accommodation, business, etc.)
- `category`: Filter by category ID
- `location`: Filter by location ID
- `min_price`: Minimum price
- `max_price`: Maximum price
- `user_id`: Filter by user ID (shows all user's listings including unapproved)
- `search`: Search in title and description
- `is_featured`: Filter featured listings
- `approved`: Filter by approval status (default: true)

**Response**:
```json
{
  "count": 100,
  "next": "http://api.example.com/api/listings/?page=2",
  "previous": null,
  "results": [
    {
      "id": "uuid-here",
      "user": {
        "id": "uuid",
        "username": "johndoe",
        "first_name": "John",
        "last_name": "Doe"
      },
      "title": "Beautiful House for Rent",
      "description": "Full description...",
      "listing_type": "house_rent",
      "price": "500.00",
      "currency": "USD",
      "location": {
        "id": 1,
        "name": "Harare",
        "code": "HRE"
      },
      "images": ["url1", "url2"],
      "status": "active",
      "approved": true,
      "views_count": 150,
      "likes_count": 25,
      "created_at": "2024-01-15T10:30:00Z"
    }
  ]
}
```

#### Create Listing

**Endpoint**: `POST /api/listings/`  
**Authentication**: Required

**Request Body**:
```json
{
  "user_id": "user-uuid-here",
  "category_id": 1,
  "business_category_id": null,
  "listing_type": "house_rent",
  "title": "Beautiful House for Rent",
  "description": "Full description of the property...",
  "price": "500.00",
  "currency": "USD",
  "location_id": 1,
  "address": "123 Main Street, Harare",
  "latitude": "-17.8292",
  "longitude": "31.0522",
  "contact_phone": "+263771234567",
  "contact_email": "contact@example.com",
  "contact_name": "John Doe",
  "images": ["url1", "url2"],
  "bedrooms": 3,
  "bathrooms": 2,
  "furnished": true,
  "parking": true,
  "wifi": true
}
```

**Response**: Returns created listing object

#### Get Listing by ID

**Endpoint**: `GET /api/listings/{id}/`  
**Authentication**: Optional

#### Update Listing

**Endpoint**: `PATCH /api/listings/{id}/` or `PUT /api/listings/{id}/`  
**Authentication**: Required (owner or admin)

#### Delete Listing

**Endpoint**: `DELETE /api/listings/{id}/`  
**Authentication**: Required (owner or admin)

---

### House Rental Endpoints

#### List House Rentals

**Endpoint**: `GET /api/house-rentals/`  
**Authentication**: Optional  
**Query Parameters**: Similar to listings (price, location, bedrooms, etc.)

**Request Body** (Create):
```json
{
  "user_id": "user-uuid",
  "title": "3 Bedroom House",
  "description": "Beautiful house...",
  "price": "500.00",
  "currency": "USD",
  "address": "123 Main St",
  "bedrooms": 3,
  "bathrooms": 2,
  "furnished": true,
  "parking": true,
  "wifi": true,
  "water": true,
  "electricity": true
}
```

#### Create House Rental

**Endpoint**: `POST /api/house-rentals/`  
**Authentication**: Required

#### Get House Rental by ID

**Endpoint**: `GET /api/house-rentals/{id}/`  
**Authentication**: Optional

#### Update House Rental

**Endpoint**: `PATCH /api/house-rentals/{id}/`  
**Authentication**: Required (owner or admin)

#### Delete House Rental

**Endpoint**: `DELETE /api/house-rentals/{id}/`  
**Authentication**: Required (owner or admin)

---

### Auction Endpoints

#### List Auctions

**Endpoint**: `GET /api/auctions/`  
**Authentication**: Optional  
**Query Parameters**:
- `status`: Filter by status (active, ended, cancelled)
- `category`: Filter by category ID
- `min_price`: Minimum starting price
- `max_price`: Maximum starting price

#### Create Auction

**Endpoint**: `POST /api/auctions/`  
**Authentication**: Required

**Request Body**:
```json
{
  "user_id": "user-uuid",
  "title": "Vintage Car Auction",
  "description": "Rare vintage car...",
  "starting_price": "10000.00",
  "currency": "USD",
  "end_time": "2024-02-15T18:00:00Z",
  "category_id": 1,
  "condition": "good",
  "images": ["url1", "url2"]
}
```

#### Get Auction by ID

**Endpoint**: `GET /api/auctions/{id}/`  
**Authentication**: Optional

#### Place Bid

**Endpoint**: `POST /api/auctions/{id}/bid/`  
**Authentication**: Required

**Request Body**:
```json
{
  "bid_amount": "10500.00"
}
```

---

### Vehicle Hire Endpoints

#### List Vehicle Hires

**Endpoint**: `GET /api/vehicle-hires/`  
**Authentication**: Optional  
**Query Parameters**:
- `vehicle_type`: Filter by type (car, truck, etc.)
- `fuel_type`: Filter by fuel type
- `transmission`: Filter by transmission
- `make`: Filter by make/brand

#### Create Vehicle Hire

**Endpoint**: `POST /api/vehicle-hires/`  
**Authentication**: Required

**Request Body**:
```json
{
  "user_id": "user-uuid",
  "title": "Toyota Corolla for Hire",
  "description": "Clean and reliable...",
  "price_per_day": "50.00",
  "currency": "USD",
  "make": "Toyota",
  "model": "Corolla",
  "year": 2020,
  "vehicle_type": "car",
  "fuel_type": "petrol",
  "transmission": "automatic",
  "seats": 5
}
```

---

### Job Endpoints

#### List Jobs

**Endpoint**: `GET /api/jobs/`  
**Authentication**: Optional  
**Query Parameters**:
- `job_type`: Filter by type (full-time, part-time, etc.)
- `experience_level`: Filter by level (entry, mid, senior, etc.)
- `job_category_id`: Filter by category
- `available`: Filter by availability
- `search`: Search in title and description

#### Create Job

**Endpoint**: `POST /api/jobs/`  
**Authentication**: Required

**Request Body**:
```json
{
  "user_id": "user-uuid",
  "title": "Software Developer",
  "description": "We are looking for...",
  "requirements": "Bachelor's degree in Computer Science...",
  "company": "Tech Company Ltd",
  "salary": "2000.00",
  "currency": "USD",
  "job_type": "full-time",
  "experience_level": "mid",
  "features": ["Remote", "Benefits", "Flexible Hours"],
  "job_category_id": 1
}
```

---

### Event Endpoints

#### List Events

**Endpoint**: `GET /api/events/`  
**Authentication**: Optional  
**Query Parameters**:
- `event_type`: Filter by type
- `category`: Filter by category ID
- `location`: Filter by location ID
- `start_date`: Filter by start date (after)
- `end_date`: Filter by end date (before)
- `is_published`: Filter published events

#### Create Event

**Endpoint**: `POST /api/events/`  
**Authentication**: Required

**Request Body**:
```json
{
  "organizer_id": "user-uuid",
  "title": "Community Soccer Match",
  "description": "Join us for a friendly match...",
  "event_type": "soccer",
  "category_id": 1,
  "event_date": "2024-02-20T15:00:00Z",
  "end_date": "2024-02-20T17:00:00Z",
  "address": "Sports Complex, Harare",
  "venue_name": "Harare Sports Complex",
  "max_participants": 22,
  "entry_fee": "5.00",
  "currency": "USD"
}
```

#### Register for Event

**Endpoint**: `POST /api/event-registrations/`  
**Authentication**: Required

**Request Body**:
```json
{
  "event": "event-uuid",
  "user": "user-uuid",
  "notes": "Looking forward to it!"
}
```

---

### Blog Post Endpoints

#### List Blog Posts

**Endpoint**: `GET /api/blog-posts/`  
**Authentication**: Optional  
**Query Parameters**:
- `category`: Filter by category ID
- `author`: Filter by author ID
- `is_published`: Filter published posts (default: true)
- `is_featured`: Filter featured posts
- `is_trending`: Filter trending posts
- `search`: Search in title and content

#### Create Blog Post

**Endpoint**: `POST /api/blog-posts/`  
**Authentication**: Required

**Request Body**:
```json
{
  "author_id": "user-uuid",
  "category_id": 1,
  "title": "How to Start a Business",
  "content": "Full blog post content...",
  "excerpt": "Short excerpt...",
  "featured_image": "image-url",
  "tags": ["business", "entrepreneurship"],
  "is_published": true
}
```

#### Get Trending Posts

**Endpoint**: `GET /api/blog-posts/?is_trending=true`  
**Authentication**: Optional

---

### Comment Endpoints

#### List Comments

**Endpoint**: `GET /api/comments/`  
**Authentication**: Optional  
**Query Parameters**:
- `content_type`: Filter by content type (listing, event, blog, discussion)
- `object_id`: Filter by object ID
- `parent`: Filter replies (null for top-level comments)

#### Create Comment

**Endpoint**: `POST /api/comments/`  
**Authentication**: Required

**Request Body**:
```json
{
  "user_id": "user-uuid",
  "content_type": "listing",
  "object_id": "listing-uuid",
  "content": "Great listing!",
  "parent": null  // or comment-uuid for replies
}
```

---

### Notification Endpoints

#### List Notifications

**Endpoint**: `GET /api/enhanced-notifications/`  
**Authentication**: Required  
**Query Parameters**:
- `is_read`: Filter by read status
- `notification_type`: Filter by type
- `priority`: Filter by priority

**Response**:
```json
{
  "count": 10,
  "results": [
    {
      "id": "uuid",
      "recipient": {
        "id": "uuid",
        "username": "johndoe"
      },
      "sender": {
        "id": "uuid",
        "username": "janedoe"
      },
      "notification_type": "like",
      "title": "New Like",
      "message": "janedoe liked your listing",
      "priority": "normal",
      "is_read": false,
      "created_at": "2024-01-15T10:30:00Z"
    }
  ]
}
```

#### Mark Notification as Read

**Endpoint**: `PATCH /api/enhanced-notifications/{id}/`  
**Authentication**: Required

**Request Body**:
```json
{
  "is_read": true
}
```

#### Create Notification

**Endpoint**: `POST /api/notifications/create/`  
**Authentication**: Required (admin or system)

**Request Body**:
```json
{
  "recipient_id": "user-uuid",
  "notification_type": "like",
  "title": "New Like",
  "message": "Someone liked your content",
  "priority": "normal",
  "content_type": "listing",
  "object_id": "listing-uuid"
}
```

---

### Category Endpoints

#### List Categories

**Endpoint**: `GET /api/categories/`  
**Authentication**: Optional  
**Description**: Get all active general categories

#### List Blog Categories

**Endpoint**: `GET /api/blog-categories/`  
**Authentication**: Optional

#### List Business Categories

**Endpoint**: `GET /api/business-categories/`  
**Authentication**: Optional

#### List Job Categories

**Endpoint**: `GET /api/job-categories/`  
**Authentication**: Optional

#### List Auction Categories

**Endpoint**: `GET /api/auction-categories/`  
**Authentication**: Optional

---

### Search Endpoint

#### Global Search

**Endpoint**: `GET /api/search/`  
**Authentication**: Optional  
**Query Parameters**:
- `q`: Search query (required)
- `type`: Content type filter (listing, event, blog, job, house_rental, vehicle_hire, auction, institution, sports_event, explore_item)
- `location`: Location filter
- `category`: Category filter
- `limit`: Results per type (default: 10)
- `offset`: Pagination offset

**Example Request**:
```
GET /api/search/?q=house&type=house_rental&location=Harare
```

**Response**:
```json
{
  "query": "house",
  "total_results": 25,
  "results": {
    "listings": {
      "count": 10,
      "items": [/* listing objects */]
    },
    "house_rentals": {
      "count": 15,
      "items": [/* house rental objects */]
    }
  }
}
```

---

### Image Upload Endpoints

#### Upload Image

**Endpoint**: `POST /api/upload-image/`  
**Authentication**: Required  
**Content-Type**: `multipart/form-data`

**Request Body** (form-data):
```
image: [file]
```

**Response**:
```json
{
  "success": true,
  "url": "/media/uploads/image.jpg",
  "filename": "image.jpg"
}
```

#### Upload Image (Base64)

**Endpoint**: `POST /api/upload-image-base64/`  
**Authentication**: Required

**Request Body**:
```json
{
  "image": "data:image/jpeg;base64,/9j/4AAQSkZJRg..."
}
```

---

### Agent Endpoints

#### List Certified Agents

**Endpoint**: `GET /api/agents/certified/`  
**Authentication**: Optional

**Response**:
```json
{
  "count": 5,
  "results": [
    {
      "id": "uuid",
      "username": "agent1",
      "first_name": "John",
      "last_name": "Agent",
      "email": "agent@example.com",
      "phone": "+263771234567",
      "agent_license_number": "LIC123",
      "is_agent_certified": true,
      "agent_discoverable": true
    }
  ]
}
```

#### Apply as Agent

**Endpoint**: `POST /api/agent-applications/`  
**Authentication**: Required

**Request Body**:
```json
{
  "user": "user-uuid",
  "service_type": "agent_application",
  "payment_reference": "PAY123456"
}
```

---

### Payment Configuration Endpoints

#### List Payment Configs

**Endpoint**: `GET /api/payment-configs/`  
**Authentication**: Required (admin)

**Response**:
```json
{
  "results": [
    {
      "id": 1,
      "service_type": "agent_application",
      "payment_url": "https://payment-gateway.com/pay",
      "amount": "50.00",
      "currency": "USD",
      "description": "Agent application fee",
      "is_active": true
    }
  ]
}
```

---

## Error Handling

### Error Response Format

All error responses follow a consistent format:

```json
{
  "success": false,
  "error": "Error message description",
  "code": "ERROR_CODE",
  "details": {
    // Additional error details (optional)
  }
}
```

### HTTP Status Codes

| Status Code | Meaning | Description |
|-------------|--------|-------------|
| `200` | OK | Request successful |
| `201` | Created | Resource created successfully |
| `204` | No Content | Request successful, no content to return |
| `400` | Bad Request | Invalid request data or parameters |
| `401` | Unauthorized | Authentication required or invalid |
| `403` | Forbidden | Insufficient permissions |
| `404` | Not Found | Resource not found |
| `405` | Method Not Allowed | HTTP method not allowed for endpoint |
| `409` | Conflict | Resource conflict (e.g., duplicate entry) |
| `422` | Unprocessable Entity | Validation errors |
| `500` | Internal Server Error | Server error |

### Common Error Codes

| Error Code | Description | HTTP Status |
|------------|-------------|-------------|
| `INVALID_PHONE` | Invalid phone number format | 400 |
| `INVALID_EMAIL` | Invalid email format | 400 |
| `OTP_EXPIRED` | OTP code has expired | 400 |
| `OTP_INVALID` | Invalid OTP code | 400 |
| `OTP_MAX_ATTEMPTS` | Maximum OTP attempts exceeded | 400 |
| `USER_EXISTS` | User already exists | 409 |
| `USER_NOT_FOUND` | User not found | 404 |
| `AUTHENTICATION_REQUIRED` | Authentication required | 401 |
| `PERMISSION_DENIED` | Insufficient permissions | 403 |
| `VALIDATION_ERROR` | Request validation failed | 422 |
| `RESOURCE_NOT_FOUND` | Requested resource not found | 404 |
| `DUPLICATE_ENTRY` | Duplicate resource | 409 |

### Validation Errors

When validation fails, the response includes field-specific errors:

```json
{
  "success": false,
  "error": "Validation failed",
  "code": "VALIDATION_ERROR",
  "details": {
    "title": ["This field is required."],
    "price": ["A valid number is required."],
    "email": ["Enter a valid email address."]
  }
}
```

### Example Error Responses

#### Authentication Error

```json
{
  "success": false,
  "error": "Authentication credentials were not provided.",
  "code": "AUTHENTICATION_REQUIRED"
}
```

#### Not Found Error

```json
{
  "success": false,
  "error": "Listing not found",
  "code": "RESOURCE_NOT_FOUND"
}
```

#### Validation Error

```json
{
  "success": false,
  "error": "Validation failed",
  "code": "VALIDATION_ERROR",
  "details": {
    "phone": ["This field is required."],
    "otp_code": ["This field is required."]
  }
}
```

---

## Best Practices

### 1. Authentication

- **Always use HTTPS** in production
- **Store tokens securely** (never in localStorage for web apps)
- **Refresh JWT tokens** before they expire
- **Handle token expiration** gracefully
- **Use API keys** for server-to-server communication

### 2. Request Handling

- **Validate input** on the client side before sending
- **Handle errors gracefully** with user-friendly messages
- **Implement retry logic** for network failures
- **Use appropriate HTTP methods** (GET for read, POST for create, etc.)
- **Include proper headers** (Content-Type, Authorization)

### 3. Pagination

Always use pagination for list endpoints:

```
GET /api/listings/?page=1&page_size=20
```

**Best Practices**:
- Default page size: 20 items
- Maximum page size: 100 items
- Always check for `next` and `previous` links
- Implement infinite scroll or "Load More" buttons

### 4. Filtering and Search

Use query parameters for filtering:

```
GET /api/listings/?listing_type=house_rent&location=1&min_price=100&max_price=1000
```

**Best Practices**:
- Combine multiple filters for precise results
- Use search parameter for text search
- Cache frequently used filter combinations
- Provide filter options in UI

### 5. Image Handling

**Best Practices**:
- Compress images before upload
- Use appropriate image formats (JPEG for photos, PNG for graphics)
- Maximum file size: 10MB per image
- Use base64 encoding for small images (< 1MB)
- Use multipart/form-data for larger images

### 6. Rate Limiting

The API may implement rate limiting. Best practices:

- **Implement exponential backoff** for retries
- **Cache responses** when appropriate
- **Batch requests** when possible
- **Monitor rate limit headers** (if provided)

### 7. Data Validation

**Client-Side Validation**:
- Validate required fields before submission
- Check data types and formats
- Validate email and phone formats
- Check numeric ranges

**Server-Side Validation**:
- Always validate on server (client validation can be bypassed)
- Return clear error messages
- Validate file uploads (type, size)

### 8. Error Handling

**Best Practices**:
- Always check `success` field in responses
- Handle all error codes appropriately
- Show user-friendly error messages
- Log errors for debugging
- Implement fallback UI for errors

### 9. Performance

**Optimization Tips**:
- **Use pagination** to limit response size
- **Request only needed fields** (if API supports field selection)
- **Cache frequently accessed data**
- **Implement lazy loading** for images
- **Use compression** for large payloads

### 10. Security

**Security Best Practices**:
- **Never expose API keys** in client-side code
- **Use HTTPS** for all requests
- **Validate and sanitize** all user input
- **Implement CSRF protection** for state-changing operations
- **Use secure password storage** (handled by API)
- **Implement proper session management**

### 11. Testing

**Testing Recommendations**:
- Test all authentication flows
- Test error scenarios
- Test edge cases (empty data, null values)
- Test pagination boundaries
- Test file uploads with various sizes
- Test concurrent requests

### 12. Documentation

**For Developers**:
- Keep API documentation updated
- Document all custom endpoints
- Provide example requests/responses
- Document error codes and meanings
- Include rate limit information

---

## Request/Response Examples

### Complete Registration Flow

#### Step 1: Send Phone OTP

```bash
curl -X POST http://your-domain.com/api/auth/send-phone-otp/ \
  -H "Content-Type: application/json" \
  -d '{
    "phone": "+263771234567",
    "purpose": "register"
  }'
```

**Response**:
```json
{
  "success": true,
  "message": "OTP sent successfully",
  "data": {
    "phone": "+263771234567",
    "expires_in": 600
  }
}
```

#### Step 2: Verify OTP

```bash
curl -X POST http://your-domain.com/api/auth/verify-phone-otp/ \
  -H "Content-Type: application/json" \
  -d '{
    "phone": "+263771234567",
    "otp_code": "123456",
    "purpose": "register"
  }'
```

#### Step 3: Register User

```bash
curl -X POST http://your-domain.com/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "phone": "+263771234567",
    "otp_code": "123456",
    "username": "johndoe",
    "first_name": "John",
    "last_name": "Doe",
    "password": "securepassword123",
    "email": "john@example.com"
  }'
```

**Response**:
```json
{
  "success": true,
  "message": "User registered successfully",
  "data": {
    "user": {
      "id": "550e8400-e29b-41d4-a716-446655440000",
      "username": "johndoe",
      "phone": "+263771234567",
      "email": "john@example.com",
      "is_phone_verified": true,
      "is_email_verified": false,
      "user_type": "registered"
    },
    "token": "9944b09199c62bcf9418ad846dd0e4bbdfc6ee4b"
  }
}
```

### Creating a Listing

```bash
curl -X POST http://your-domain.com/api/listings/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Token 9944b09199c62bcf9418ad846dd0e4bbdfc6ee4b" \
  -d '{
    "user_id": "550e8400-e29b-41d4-a716-446655440000",
    "listing_type": "house_rent",
    "title": "Beautiful 3 Bedroom House",
    "description": "Spacious 3 bedroom house in quiet neighborhood...",
    "price": "500.00",
    "currency": "USD",
    "location_id": 1,
    "address": "123 Main Street, Harare",
    "latitude": "-17.8292",
    "longitude": "31.0522",
    "contact_phone": "+263771234567",
    "bedrooms": 3,
    "bathrooms": 2,
    "furnished": true,
    "parking": true,
    "wifi": true
  }'
```

**Response**:
```json
{
  "id": "660e8400-e29b-41d4-a716-446655440001",
  "user": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "username": "johndoe",
    "first_name": "John",
    "last_name": "Doe"
  },
  "title": "Beautiful 3 Bedroom House",
  "description": "Spacious 3 bedroom house...",
  "listing_type": "house_rent",
  "price": "500.00",
  "currency": "USD",
  "status": "active",
  "approved": false,
  "created_at": "2024-01-15T10:30:00Z"
}
```

### Creating a House Rental

```bash
curl -X POST http://your-domain.com/api/house-rentals/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Token 9944b09199c62bcf9418ad846dd0e4bbdfc6ee4b" \
  -d '{
    "user_id": "550e8400-e29b-41d4-a716-446655440000",
    "title": "Modern Apartment for Rent",
    "description": "Fully furnished modern apartment...",
    "price": "400.00",
    "currency": "USD",
    "address": "456 Park Avenue, Harare",
    "bedrooms": 2,
    "bathrooms": 1,
    "furnished": true,
    "parking": true,
    "wifi": true,
    "water": true,
    "electricity": true
  }'
```

### Uploading an Image

```bash
curl -X POST http://your-domain.com/api/upload-image/ \
  -H "Authorization: Token 9944b09199c62bcf9418ad846dd0e4bbdfc6ee4b" \
  -F "image=@/path/to/image.jpg"
```

**Response**:
```json
{
  "success": true,
  "url": "/media/uploads/image_abc123.jpg",
  "filename": "image_abc123.jpg"
}
```

### Searching

```bash
curl -X GET "http://your-domain.com/api/search/?q=house&type=house_rental&location=Harare" \
  -H "Authorization: Token 9944b09199c62bcf9418ad846dd0e4bbdfc6ee4b"
```

**Response**:
```json
{
  "query": "house",
  "total_results": 15,
  "results": {
    "house_rentals": {
      "count": 15,
      "items": [
        {
          "id": 1,
          "title": "Beautiful House",
          "price": "500.00",
          "address": "123 Main St"
        }
      ]
    }
  }
}
```

---

## Additional Resources

### Field Type Reference

| Type | Description | Example |
|------|-------------|---------|
| `String` | Text string | `"Hello World"` |
| `Integer` | Whole number | `42` |
| `Decimal` | Decimal number | `"500.00"` |
| `Float` | Floating point number | `31.0522` |
| `Boolean` | True/false | `true` or `false` |
| `Date` | Date only | `"2024-01-15"` |
| `DateTime` | Date and time | `"2024-01-15T10:30:00Z"` |
| `Email` | Email address | `"user@example.com"` |
| `URL` | Web URL | `"https://example.com"` |
| `UUID` | Unique identifier | `"550e8400-e29b-41d4-a716-446655440000"` |
| `JSON` | JSON object/array | `{"key": "value"}` or `["item1", "item2"]` |
| `Image` | Image file | Upload via multipart/form-data |
| `ForeignKey` | Reference to another model | Use `{model}_id` in requests |

### Date/Time Format

All dates and times are in **ISO 8601** format:

- **Date**: `YYYY-MM-DD` (e.g., `2024-01-15`)
- **DateTime**: `YYYY-MM-DDTHH:MM:SSZ` (e.g., `2024-01-15T10:30:00Z`)
- **Time Zone**: UTC (Z suffix)

### Currency Format

- Currency codes follow **ISO 4217** standard (e.g., `USD`, `ZWL`)
- Amounts are returned as strings with 2 decimal places (e.g., `"500.00"`)
- Always include currency code with price fields

### Phone Number Format

- Recommended format: International format with country code
- Example: `+263771234567` (Zimbabwe)
- Include `+` prefix and country code

### Image Requirements

- **Supported formats**: JPEG, PNG, GIF, WebP
- **Maximum file size**: 10MB per image
- **Recommended dimensions**: 
  - Profile pictures: 400x400px
  - Listing images: 1200x800px
  - Thumbnails: 300x300px

---

## Support and Contact

For API support, questions, or bug reports:

- **Documentation**: This file
- **Base URL**: `http://your-domain.com/api/`
- **API Version**: v1

---

## Changelog

### Version 1.0
- Initial API documentation
- Complete model documentation
- All endpoint documentation
- Error handling guide
- Best practices

---

**Documentation Last Updated**: January 2024  
**API Version**: 1.0

---

*End of Documentation*

