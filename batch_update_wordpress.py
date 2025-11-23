#!/usr/bin/env python3
"""
Batch update WordPress posts with navigation categories from CSV files.

This script reads CSV files with navigation categories and updates the corresponding
WordPress posts via the REST API.

Requirements:
    pip install requests

Usage:
    python batch_update_wordpress.py --site-url https://yoursite.com --username admin --password password
"""

import csv
import sys
import json
import time
import argparse
from pathlib import Path
from typing import Dict, List, Optional
import requests
from requests.auth import HTTPBasicAuth
import glob


class WordPressUpdater:
    """Handle WordPress post updates via REST API."""
    
    def __init__(self, site_url: str, username: str, password: str, app_password: str = None):
        """
        Initialize WordPress updater.
        
        Args:
            site_url: WordPress site URL (e.g., https://yoursite.com)
            username: WordPress username
            password: WordPress password (or use app_password for better security)
            app_password: Application password (recommended for security)
        """
        self.site_url = site_url.rstrip('/')
        self.username = username
        
        # Use app password if provided, otherwise use regular password
        if app_password:
            self.auth = HTTPBasicAuth(username, app_password)
        else:
            self.auth = HTTPBasicAuth(username, password)
        
        self.api_base = f"{self.site_url}/wp-json/wp/v2"
        self.session = requests.Session()
        self.session.auth = self.auth
        
        # Statistics
        self.stats = {
            'total_posts': 0,
            'updated': 0,
            'not_found': 0,
            'errors': 0,
            'skipped': 0
        }
        
    def test_connection(self) -> bool:
        """Test connection to WordPress site."""
        try:
            response = self.session.get(f"{self.api_base}/users/me", timeout=10)
            if response.status_code == 200:
                user_data = response.json()
                print(f"✓ Connected to WordPress as: {user_data.get('name', username)}")
                return True
            else:
                print(f"✗ Connection failed: {response.status_code} - {response.text}")
                return False
        except Exception as e:
            print(f"✗ Connection error: {e}")
            return False
    
    def find_post_by_slug(self, slug: str) -> Optional[Dict]:
        """Find a post by its slug."""
        try:
            response = self.session.get(
                f"{self.api_base}/posts",
                params={'slug': slug, 'per_page': 1},
                timeout=10
            )
            if response.status_code == 200:
                posts = response.json()
                if posts:
                    return posts[0]
            return None
        except Exception as e:
            print(f"  Error finding post by slug '{slug}': {e}")
            return None
    
    def find_post_by_id(self, post_id: str) -> Optional[Dict]:
        """Find a post by its ID."""
        try:
            response = self.session.get(
                f"{self.api_base}/posts/{post_id}",
                timeout=10
            )
            if response.status_code == 200:
                return response.json()
            return None
        except Exception as e:
            print(f"  Error finding post by ID '{post_id}': {e}")
            return None
    
    def find_post_by_url(self, url: str) -> Optional[Dict]:
        """Find a post by its URL/permalink."""
        # Extract slug from URL
        slug = url.rstrip('/').split('/')[-1]
        if slug:
            return self.find_post_by_slug(slug)
        return None
    
    def update_post_custom_field(self, post_id: int, field_name: str, value: str) -> bool:
        """
        Update a post's custom field (meta field).
        
        Args:
            post_id: WordPress post ID
            field_name: Custom field name
            value: Value to set
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Get current post data
            response = self.session.get(f"{self.api_base}/posts/{post_id}", timeout=10)
            if response.status_code != 200:
                return False
            
            post_data = response.json()
            
            # Update meta field
            meta_data = post_data.get('meta', {})
            meta_data[field_name] = value
            
            # Update post
            update_response = self.session.post(
                f"{self.api_base}/posts/{post_id}",
                json={'meta': meta_data},
                timeout=10
            )
            
            return update_response.status_code == 200
            
        except Exception as e:
            print(f"  Error updating custom field: {e}")
            return False
    
    def update_post_taxonomy(self, post_id: int, taxonomy: str, terms: List[str]) -> bool:
        """
        Update a post's taxonomy terms.
        
        Args:
            post_id: WordPress post ID
            taxonomy: Taxonomy name (e.g., 'category', 'post_tag', 'nav_category')
            terms: List of term names or slugs
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Get or create terms
            term_ids = []
            for term_name in terms:
                if not term_name.strip():
                    continue
                
                # Check if term exists
                response = self.session.get(
                    f"{self.api_base}/{taxonomy}",
                    params={'search': term_name, 'per_page': 1},
                    timeout=10
                )
                
                if response.status_code == 200:
                    existing_terms = response.json()
                    if existing_terms:
                        term_ids.append(existing_terms[0]['id'])
                    else:
                        # Create new term
                        create_response = self.session.post(
                            f"{self.api_base}/{taxonomy}",
                            json={'name': term_name},
                            timeout=10
                        )
                        if create_response.status_code == 201:
                            term_ids.append(create_response.json()['id'])
            
            if not term_ids:
                return True  # No terms to add
            
            # Update post with terms
            update_response = self.session.post(
                f"{self.api_base}/posts/{post_id}",
                json={taxonomy: term_ids},
                timeout=10
            )
            
            return update_response.status_code == 200
            
        except Exception as e:
            print(f"  Error updating taxonomy: {e}")
            return False
    
    def update_post_navigation(self, post_data: Dict, navigation_categories: str) -> bool:
        """
        Update a post with navigation categories.
        
        This can be done in multiple ways:
        1. As a custom field (meta)
        2. As taxonomy terms
        3. As a custom taxonomy
        
        Args:
            post_data: WordPress post data
            navigation_categories: Semicolon-separated list of categories
            
        Returns:
            True if successful, False otherwise
        """
        if not navigation_categories or not navigation_categories.strip():
            return True  # Nothing to update
        
        post_id = post_data['id']
        categories = [c.strip() for c in navigation_categories.split(';') if c.strip()]
        
        if not categories:
            return True
        
        # Option 1: Update as custom field
        success1 = self.update_post_custom_field(post_id, 'navigation_categories', navigation_categories)
        
        # Option 2: Update as custom taxonomy (if 'nav_category' taxonomy exists)
        # Uncomment if you want to use taxonomy instead of custom field
        # success2 = self.update_post_taxonomy(post_id, 'nav_category', categories)
        
        return success1
    
    def process_csv_file(self, csv_file: Path, dry_run: bool = False, 
                        batch_size: int = 10, delay: float = 1.0) -> Dict:
        """
        Process a CSV file and update WordPress posts.
        
        Args:
            csv_file: Path to CSV file
            dry_run: If True, don't actually update posts
            batch_size: Number of posts to process before showing progress
            delay: Delay between API calls (seconds)
            
        Returns:
            Dictionary with processing statistics
        """
        print(f"\nProcessing: {csv_file.name}")
        print("-" * 60)
        
        file_stats = {
            'total': 0,
            'updated': 0,
            'not_found': 0,
            'errors': 0,
            'skipped': 0
        }
        
        try:
            with open(csv_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                rows = list(reader)
            
            file_stats['total'] = len(rows)
            
            for i, row in enumerate(rows, 1):
                navigation = row.get('navigation', '').strip()
                post_slug = row.get('post_slug', '').strip()
                post_id = row.get('post_id', '').strip()
                link = row.get('link', '').strip()
                title = row.get('title', '').strip()
                
                if not navigation:
                    file_stats['skipped'] += 1
                    continue
                
                # Find post
                post = None
                if post_id:
                    post = self.find_post_by_id(post_id)
                elif post_slug:
                    post = self.find_post_by_slug(post_slug)
                elif link:
                    post = self.find_post_by_url(link)
                
                if not post:
                    print(f"  [{i}/{len(rows)}] ✗ Post not found: {title[:50]}")
                    file_stats['not_found'] += 1
                    self.stats['not_found'] += 1
                    continue
                
                # Update post
                if dry_run:
                    print(f"  [{i}/{len(rows)}] [DRY RUN] Would update: {title[:50]}")
                    print(f"    Navigation: {navigation}")
                    file_stats['updated'] += 1
                else:
                    success = self.update_post_navigation(post, navigation)
                    if success:
                        print(f"  [{i}/{len(rows)}] ✓ Updated: {title[:50]}")
                        file_stats['updated'] += 1
                        self.stats['updated'] += 1
                    else:
                        print(f"  [{i}/{len(rows)}] ✗ Error updating: {title[:50]}")
                        file_stats['errors'] += 1
                        self.stats['errors'] += 1
                    
                    # Rate limiting
                    if i % batch_size == 0:
                        print(f"    ... processed {i} posts, pausing {delay}s ...")
                        time.sleep(delay)
            
            self.stats['total_posts'] += file_stats['total']
            
        except Exception as e:
            print(f"  ✗ Error processing file: {e}")
            file_stats['errors'] += 1
        
        return file_stats


def main():
    parser = argparse.ArgumentParser(
        description='Batch update WordPress posts with navigation categories',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Dry run (test without updating)
  python batch_update_wordpress.py --site-url https://yoursite.com --username admin --app-password xxxx --dry-run
  
  # Update posts from a specific CSV file
  python batch_update_wordpress.py --site-url https://yoursite.com --username admin --app-password xxxx --file foodchannel_Food_amp_Drink.csv
  
  # Update posts from all CSV files
  python batch_update_wordpress.py --site-url https://yoursite.com --username admin --app-password xxxx --all-files

Note: For security, use Application Passwords instead of your main password.
      Create one at: WordPress Admin → Users → Your Profile → Application Passwords
        """
    )
    
    parser.add_argument('--site-url', required=True,
                       help='WordPress site URL (e.g., https://yoursite.com)')
    parser.add_argument('--username', required=True,
                       help='WordPress username')
    parser.add_argument('--password',
                       help='WordPress password (less secure)')
    parser.add_argument('--app-password',
                       help='WordPress application password (recommended)')
    parser.add_argument('--file',
                       help='Specific CSV file to process')
    parser.add_argument('--all-files', action='store_true',
                       help='Process all foodchannel_*.csv files')
    parser.add_argument('--pattern', default='foodchannel_*.csv',
                       help='File pattern to match (default: foodchannel_*.csv)')
    parser.add_argument('--dry-run', action='store_true',
                       help='Test run without actually updating posts')
    parser.add_argument('--batch-size', type=int, default=10,
                       help='Number of posts to process before pause (default: 10)')
    parser.add_argument('--delay', type=float, default=1.0,
                       help='Delay between batches in seconds (default: 1.0)')
    
    args = parser.parse_args()
    
    # Validate arguments
    if not args.app_password and not args.password:
        print("Error: Either --password or --app-password must be provided")
        sys.exit(1)
    
    if not args.file and not args.all_files:
        print("Error: Either --file or --all-files must be specified")
        sys.exit(1)
    
    # Initialize updater
    updater = WordPressUpdater(
        site_url=args.site_url,
        username=args.username,
        password=args.password or '',
        app_password=args.app_password
    )
    
    # Test connection
    print("Testing WordPress connection...")
    if not updater.test_connection():
        print("\n✗ Failed to connect to WordPress. Please check:")
        print("  - Site URL is correct")
        print("  - Username and password are correct")
        print("  - WordPress REST API is enabled")
        print("  - Application password is set up correctly (if using)")
        sys.exit(1)
    
    if args.dry_run:
        print("\n⚠ DRY RUN MODE - No posts will be updated\n")
    
    # Process files
    if args.file:
        csv_files = [Path(args.file)]
    else:
        csv_files = [Path(f) for f in glob.glob(args.pattern)]
        csv_files = [f for f in csv_files if not f.name.endswith('_nav.csv')]
        csv_files = sorted(csv_files)
    
    print(f"\nFound {len(csv_files)} CSV file(s) to process")
    
    for csv_file in csv_files:
        if not csv_file.exists():
            print(f"✗ File not found: {csv_file}")
            continue
        
        stats = updater.process_csv_file(
            csv_file,
            dry_run=args.dry_run,
            batch_size=args.batch_size,
            delay=args.delay
        )
        
        print(f"\nFile summary:")
        print(f"  Total rows: {stats['total']}")
        print(f"  Updated: {stats['updated']}")
        print(f"  Not found: {stats['not_found']}")
        print(f"  Errors: {stats['errors']}")
        print(f"  Skipped (no navigation): {stats['skipped']}")
    
    # Final summary
    print("\n" + "=" * 60)
    print("FINAL SUMMARY")
    print("=" * 60)
    print(f"Total posts processed: {updater.stats['total_posts']}")
    print(f"Successfully updated: {updater.stats['updated']}")
    print(f"Not found: {updater.stats['not_found']}")
    print(f"Errors: {updater.stats['errors']}")
    print(f"Skipped: {updater.stats['skipped']}")
    
    if args.dry_run:
        print("\n⚠ This was a DRY RUN - no posts were actually updated")


if __name__ == '__main__':
    main()
