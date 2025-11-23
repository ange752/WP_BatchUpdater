#!/usr/bin/env python3
"""
Quick test script to verify WordPress REST API connection.

Usage:
    python test_wordpress_connection.py --site https://yoursite.com --username admin --app-password your_password
"""

import requests
import argparse
import sys


def test_connection(site_url, username, app_password):
    """Test WordPress REST API connection."""
    site_url = site_url.rstrip('/')
    api_url = f"{site_url}/wp-json/wp/v2"
    
    print(f"Testing connection to: {site_url}")
    print(f"API endpoint: {api_url}")
    print()
    
    # Test 1: Check if REST API is available
    print("1. Testing REST API availability...")
    try:
        response = requests.get(f"{api_url}/", timeout=10)
        if response.status_code == 200:
            print("   ✓ REST API is available")
        else:
            print(f"   ✗ REST API returned: {response.status_code}")
            return False
    except Exception as e:
        print(f"   ✗ Error: {e}")
        return False
    
    # Test 2: Authenticate
    print("2. Testing authentication...")
    try:
        response = requests.get(
            f"{api_url}/users/me",
            auth=(username, app_password),
            timeout=10
        )
        if response.status_code == 200:
            user_data = response.json()
            print(f"   ✓ Authentication successful")
            print(f"   ✓ Logged in as: {user_data.get('name', username)}")
            print(f"   ✓ User ID: {user_data.get('id')}")
            print(f"   ✓ Email: {user_data.get('email', 'N/A')}")
        else:
            print(f"   ✗ Authentication failed: {response.status_code}")
            print(f"   Response: {response.text[:200]}")
            print()
            print("   Common issues:")
            print("   - Using regular password instead of Application Password")
            print("   - Application Password not created in WordPress")
            print("   - Username is incorrect")
            return False
    except Exception as e:
        print(f"   ✗ Error: {e}")
        return False
    
    # Test 3: Check permissions
    print("3. Testing permissions...")
    try:
        response = requests.get(
            f"{api_url}/posts",
            params={'per_page': 1},
            auth=(username, app_password),
            timeout=10
        )
        if response.status_code == 200:
            print("   ✓ Can read posts")
        else:
            print(f"   ✗ Cannot read posts: {response.status_code}")
            return False
    except Exception as e:
        print(f"   ✗ Error: {e}")
        return False
    
    # Test 4: Check category access
    print("4. Testing category access...")
    try:
        response = requests.get(
            f"{api_url}/categories",
            params={'per_page': 5},
            auth=(username, app_password),
            timeout=10
        )
        if response.status_code == 200:
            categories = response.json()
            print(f"   ✓ Can access categories ({len(categories)} found)")
        else:
            print(f"   ✗ Cannot access categories: {response.status_code}")
            return False
    except Exception as e:
        print(f"   ✗ Error: {e}")
        return False
    
    print()
    print("=" * 60)
    print("✓ All tests passed! Ready to update posts.")
    print("=" * 60)
    return True


if __name__ == '__main__':
    parser = argparse.ArgumentParser(
        description='Test WordPress REST API connection'
    )
    parser.add_argument('--site', required=True,
                       help='WordPress site URL (e.g., https://example.com)')
    parser.add_argument('--username', required=True,
                       help='WordPress username')
    parser.add_argument('--app-password', required=True,
                       help='WordPress Application Password')
    
    args = parser.parse_args()
    
    success = test_connection(args.site, args.username, args.app_password)
    sys.exit(0 if success else 1)

