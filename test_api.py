#!/usr/bin/env python3
"""
Test script to verify the Schools API is working correctly with the created test users.
"""

import requests
import json

BASE_URL = "http://localhost:8000/api"

def test_role_login(role, user_id, password):
    """Test role-based login"""
    url = f"{BASE_URL}/role-login"
    data = {
        "role": role,
        "id": user_id,
        "password": password
    }
    
    try:
        response = requests.post(url, json=data)
        if response.status_code == 200:
            result = response.json()
            print(f"✅ {role.title()} login successful:")
            print(f"   User: {result['user']['name']} ({result['user']['username']})")
            print(f"   Role: {result['user']['role']}")
            print(f"   Token: {result['token'][:20]}...")
            return result['token']
        else:
            print(f"❌ {role.title()} login failed: {response.status_code}")
            print(f"   Response: {response.text}")
            return None
    except requests.exceptions.ConnectionError:
        print(f"❌ Connection failed - is the server running on port 8000?")
        return None
    except Exception as e:
        print(f"❌ {role.title()} login error: {e}")
        return None

def test_api_endpoint(token, endpoint, description):
    """Test an API endpoint with authentication"""
    url = f"{BASE_URL}/{endpoint}"
    headers = {"Authorization": f"Token {token}"}
    
    try:
        response = requests.get(url, headers=headers)
        if response.status_code == 200:
            data = response.json()
            count = len(data) if isinstance(data, list) else 1
            print(f"✅ {description}: {count} items")
            return True
        else:
            print(f"❌ {description} failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ {description} error: {e}")
        return False

def main():
    print("🧪 Testing Schools API with created test users")
    print("=" * 50)
    
    # Test credentials for each role
    test_cases = [
        ("admin", "ADM001", "admin123"),
        ("teacher", "TCH001", "teacher123"),
        ("student", "STU001", "student123"),
        ("staff", "STF001", "staff123"),
        ("parent", "PAR001", "parent123"),
    ]
    
    successful_logins = 0
    total_tests = 0
    
    for role, user_id, password in test_cases:
        print(f"\n🔐 Testing {role.title()} Login...")
        token = test_role_login(role, user_id, password)
        
        if token:
            successful_logins += 1
            
            # Test some API endpoints
            print(f"📊 Testing {role.title()} API Access...")
            endpoints_to_test = [
                ("users", "Users list"),
                ("subjects", "Subjects list"),
                ("classes", "Classes list"),
                ("locations", "Locations list"),
            ]
            
            for endpoint, description in endpoints_to_test:
                test_api_endpoint(token, endpoint, description)
        
        total_tests += 1
    
    print("\n" + "=" * 50)
    print(f"📈 Test Results: {successful_logins}/{total_tests} roles logged in successfully")
    
    if successful_logins == total_tests:
        print("🎉 All tests passed! The API is working correctly.")
    else:
        print("⚠️  Some tests failed. Check the output above for details.")
    
    print("\n📋 Test User Credentials Summary:")
    print("-" * 30)
    for role, user_id, password in test_cases:
        print(f"{role.title():>8}: ID={user_id}, Password={password}")

if __name__ == "__main__":
    main()
