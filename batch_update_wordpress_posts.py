#!/usr/bin/env python3
"""
Batch update WordPress posts with navigation categories.

This script reads from CSV files and updates posts in a live WordPress site
using the WordPress REST API.

Features:
- Reads navigation categories from CSV files
- Updates posts via WordPress REST API
- Handles authentication (Application Password or OAuth)
- Batch processing with rate limiting
- Error handling and logging
- Dry-run mode for testing
"""

import csv
import sys
import json
import time
import requests
import html
from pathlib import Path
from typing import Dict, List, Optional
from collections import defaultdict
import argparse
import openpyxl
import glob


class WordPressUpdater:
    """Class to handle WordPress post updates via REST API."""
    
    def __init__(self, site_url: str, username: str, app_password: str, 
                 dry_run: bool = False, add_to_existing: bool = True):
        """
        Initialize WordPress updater.
        
        Args:
            site_url: WordPress site URL (e.g., 'https://example.com')
            username: WordPress username
            app_password: WordPress Application Password (not regular password)
            dry_run: If True, don't actually update posts, just simulate
            add_to_existing: If True, add navigation categories to existing categories (default: True)
        """
        self.site_url = site_url.rstrip('/')
        self.api_url = f"{self.site_url}/wp-json/wp/v2"
        self.username = username
        self.app_password = app_password
        self.dry_run = dry_run
        self.add_to_existing = add_to_existing
        self.session = requests.Session()
        self.session.auth = (username, app_password)
        self.session.headers.update({
            'Content-Type': 'application/json',
            'User-Agent': 'WordPress-Batch-Updater/1.0'
        })
        
        # Statistics
        self.stats = {
            'total_posts': 0,
            'updated': 0,
            'skipped': 0,
            'errors': 0,
            'errors_list': [],
            'not_found': 0,
            'not_found_list': []  # List of posts that weren't found
        }
    
    def test_connection(self) -> bool:
        """Test connection to WordPress site."""
        try:
            response = self.session.get(f"{self.api_url}/users/me", timeout=10)
            if response.status_code == 200:
                user_data = response.json()
                print(f"✓ Connected to WordPress site: {self.site_url}")
                print(f"  Logged in as: {user_data.get('name', self.username)}")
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
                f"{self.api_url}/posts",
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
            response = self.session.get(f"{self.api_url}/posts/{post_id}", timeout=10)
            if response.status_code == 200:
                return response.json()
            return None
        except Exception as e:
            print(f"  Error finding post by ID '{post_id}': {e}")
            return None
    
    def update_post_categories(self, post_id: int, navigation_categories: List[str], 
                              existing_categories: List[Dict] = None, 
                              add_to_existing: bool = False) -> bool:
        """
        Update post with navigation categories.
        
        Args:
            post_id: WordPress post ID
            navigation_categories: List of navigation category names (can be multiple)
            existing_categories: Existing categories on the post (optional)
            add_to_existing: If True, add to existing categories; if False, replace all
            
        Returns:
            True if successful, False otherwise
        """
        if self.dry_run:
            action = "add to" if add_to_existing else "replace with"
            print(f"  [DRY RUN] Would {action} post {post_id} categories: {navigation_categories}")
            return True
        
        try:
            # Get or create category IDs for navigation categories
            navigation_category_ids = []
            for cat_name in navigation_categories:
                cat_id = self.get_or_create_category(cat_name)
                if cat_id:
                    navigation_category_ids.append(cat_id)
            
            if not navigation_category_ids:
                print(f"  Warning: No valid categories found for post {post_id}")
                return False
            
            # Determine final category list
            if add_to_existing and existing_categories:
                # Get existing category IDs
                existing_category_ids = [cat.get('id') for cat in existing_categories if cat.get('id')]
                
                # Find which navigation categories are already assigned (to avoid duplicates)
                existing_set = set(existing_category_ids)
                new_category_ids = [cat_id for cat_id in navigation_category_ids if cat_id not in existing_set]
                duplicates = [cat_id for cat_id in navigation_category_ids if cat_id in existing_set]
                
                # Combine, removing duplicates (using set to ensure no duplicates)
                final_category_ids = list(set(existing_category_ids + navigation_category_ids))
                
                # Log what's happening
                if duplicates:
                    duplicate_names = []
                    for dup_id in duplicates:
                        for cat in existing_categories:
                            if cat.get('id') == dup_id:
                                duplicate_names.append(cat.get('name', f'ID:{dup_id}'))
                                break
                    if duplicate_names:
                        print(f"    Skipping {len(duplicates)} duplicate categories: {', '.join(duplicate_names[:3])}{'...' if len(duplicate_names) > 3 else ''}")
                
                if new_category_ids:
                    print(f"    Adding {len(new_category_ids)} new categories")
            else:
                # Replace all categories with navigation categories
                final_category_ids = navigation_category_ids
            
            # Update post with categories
            update_data = {
                'categories': final_category_ids
            }
            
            response = self.session.post(
                f"{self.api_url}/posts/{post_id}",
                json=update_data,
                timeout=10
            )
            
            if response.status_code == 200:
                if add_to_existing and existing_categories:
                    # Count how many were actually new vs duplicates
                    existing_set = set([cat.get('id') for cat in existing_categories if cat.get('id')])
                    new_count = len([cat_id for cat_id in navigation_category_ids if cat_id not in existing_set])
                    duplicate_count = len(navigation_category_ids) - new_count
                    total_final = len(final_category_ids)
                    if duplicate_count > 0:
                        print(f"    ✓ Updated: {total_final} total categories ({new_count} new, {duplicate_count} already existed - skipped)")
                    else:
                        print(f"    ✓ Updated: {total_final} total categories ({new_count} new)")
                else:
                    print(f"    ✓ Set {len(final_category_ids)} categories")
                return True
            else:
                error_msg = f"Post {post_id}: {response.status_code} - {response.text}"
                print(f"  ✗ {error_msg}")
                self.stats['errors_list'].append(error_msg)
                return False
                
        except Exception as e:
            error_msg = f"Post {post_id}: {e}"
            print(f"  ✗ {error_msg}")
            self.stats['errors_list'].append(error_msg)
            return False
    
    def get_or_create_category(self, category_name: str) -> Optional[int]:
        """Get category ID by name, or create if it doesn't exist."""
        try:
            # Search for existing category
            response = self.session.get(
                f"{self.api_url}/categories",
                params={'search': category_name, 'per_page': 100},
                timeout=10
            )
            
            if response.status_code == 200:
                categories = response.json()
                # Try exact match first
                for cat in categories:
                    if cat['name'].lower() == category_name.lower():
                        return cat['id']
                
                # Try slug match
                slug = category_name.lower().replace(' ', '-').replace('&', 'and')
                for cat in categories:
                    if cat['slug'] == slug:
                        return cat['id']
            
            # Create new category if not found
            if not self.dry_run:
                create_data = {
                    'name': category_name,
                    'slug': category_name.lower().replace(' ', '-').replace('&', 'and')
                }
                response = self.session.post(
                    f"{self.api_url}/categories",
                    json=create_data,
                    timeout=10
                )
                if response.status_code == 201:
                    return response.json()['id']
            
            return None
            
        except Exception as e:
            print(f"  Error getting/creating category '{category_name}': {e}")
            return None
    
    def update_post_from_csv_row(self, row: Dict) -> bool:
        """
        Update a post from a CSV row.
        
        Expected CSV columns:
        - post_id or post_slug: To identify the post
        - navigation: Semicolon-separated list of categories
        """
        # Get post identifier
        post_id = (row.get('post_id') or '').strip() if row.get('post_id') else ''
        post_slug = (row.get('post_slug') or '').strip() if row.get('post_slug') else ''
        
        if not post_id and not post_slug:
            print(f"  ✗ Row missing post_id and post_slug")
            self.stats['skipped'] += 1
            return False
        
        # Find the post
        post = None
        if post_id:
            post = self.find_post_by_id(post_id)
        elif post_slug:
            post = self.find_post_by_slug(post_slug)
        
        if not post:
            identifier = f"ID={post_id}" if post_id else f"slug={post_slug}"
            title = row.get('title', 'Unknown')[:60]
            print(f"  ✗ Post not found: {identifier} ({title})")
            self.stats['skipped'] += 1
            self.stats['not_found'] += 1
            self.stats['not_found_list'].append({
                'post_id': post_id or '',
                'post_slug': post_slug or '',
                'title': title,
                'navigation': row.get('navigation', '')
            })
            return False
        
        # Get navigation categories
        navigation = (row.get('navigation') or '').strip() if row.get('navigation') else ''
        if not navigation:
            print(f"  - Post {post['id']} ({post.get('slug', 'unknown')}): No navigation categories")
            self.stats['skipped'] += 1
            return False
        
        # Decode HTML entities (e.g., &amp; -> &, &lt; -> <, etc.)
        navigation = html.unescape(navigation)
        
        # Handle both semicolon and comma separators
        # First try semicolon (preferred), then comma
        if ';' in navigation:
            categories = [c.strip() for c in navigation.split(';') if c.strip()]
        elif ',' in navigation:
            # Use comma separator, but be careful - could be part of category name
            # Split on comma, but only if it looks like a list (multiple items)
            parts = [c.strip() for c in navigation.split(',') if c.strip()]
            if len(parts) > 1:
                categories = parts
            else:
                # Single category with comma in name, treat as one category
                categories = [navigation]
        else:
            # Single category, no separator
            categories = [navigation.strip()] if navigation.strip() else []
        
        # Decode HTML entities in each category name
        categories = [html.unescape(cat) for cat in categories]
        
        if not categories:
            self.stats['skipped'] += 1
            return False
        
        # Get existing categories if we're adding to them
        existing_categories = None
        if self.add_to_existing:
            existing_categories = post.get('categories', [])
            # Fetch full category details if needed
            if existing_categories and isinstance(existing_categories[0], int):
                # We have category IDs, fetch details
                try:
                    cat_details = []
                    for cat_id in existing_categories[:10]:  # Limit to avoid too many requests
                        cat_response = self.session.get(f"{self.api_url}/categories/{cat_id}", timeout=5)
                        if cat_response.status_code == 200:
                            cat_details.append(cat_response.json())
                    existing_categories = cat_details
                except:
                    existing_categories = [{'id': cid} for cid in existing_categories]
        
        # Update the post
        action = "Adding to" if self.add_to_existing else "Setting"
        print(f"  {action} categories for post {post['id']} ({post.get('slug', 'unknown')}): {categories}")
        if self.add_to_existing and existing_categories:
            existing_names = [c.get('name', f"ID:{c.get('id')}") for c in existing_categories[:5]]
            print(f"    Existing categories: {', '.join(existing_names)}{'...' if len(existing_categories) > 5 else ''}")
        
        success = self.update_post_categories(
            post['id'], 
            categories, 
            existing_categories=existing_categories,
            add_to_existing=self.add_to_existing
        )
        
        if success:
            self.stats['updated'] += 1
        else:
            self.stats['errors'] += 1
        
        return success
    
    def read_csv_file(self, file_path: str) -> List[Dict]:
        """Read rows from a CSV file."""
        rows = []
        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            rows = list(reader)
        return rows
    
    def read_excel_file(self, file_path: str, sheet_name: Optional[str] = None) -> List[Dict]:
        """
        Read rows from an Excel file.
        
        Args:
            file_path: Path to Excel file
            sheet_name: Specific sheet to read (None = first sheet)
            
        Returns:
            List of dictionaries (one per row)
        """
        rows = []
        try:
            wb = openpyxl.load_workbook(file_path, data_only=True)
            
            # Determine which sheet to read
            if sheet_name:
                if sheet_name not in wb.sheetnames:
                    print(f"  Warning: Sheet '{sheet_name}' not found. Available sheets: {wb.sheetnames}")
                    return []
                ws = wb[sheet_name]
            else:
                ws = wb.active
            
            # Read headers from first row
            headers = []
            for cell in ws[1]:
                headers.append(str(cell.value) if cell.value else '')
            
            # Read data rows
            for row in ws.iter_rows(min_row=2, values_only=True):
                if not any(row):  # Skip empty rows
                    continue
                row_dict = {}
                for i, value in enumerate(row):
                    header = headers[i] if i < len(headers) else f'Column{i+1}'
                    # Convert value to string, handle None
                    row_dict[header] = str(value) if value is not None else ''
                rows.append(row_dict)
            
        except Exception as e:
            print(f"  Error reading Excel file: {e}")
            raise
        
        return rows
    
    def process_file(self, file_path: str, delay: float = 0.5, sheet_name: Optional[str] = None):
        """
        Process a CSV or Excel file and update posts.
        
        Args:
            file_path: Path to CSV or Excel file
            delay: Delay between requests (seconds) to avoid rate limiting
            sheet_name: For Excel files, specific sheet to process (None = all sheets)
        """
        file_ext = Path(file_path).suffix.lower()
        
        if file_ext == '.csv':
            print(f"\nProcessing CSV file: {file_path}")
            try:
                rows = self.read_csv_file(file_path)
            except Exception as e:
                print(f"✗ Error reading CSV file: {e}")
                self.stats['errors'] += 1
                return
        elif file_ext in ['.xlsx', '.xls']:
            print(f"\nProcessing Excel file: {file_path}")
            try:
                if sheet_name:
                    rows = self.read_excel_file(file_path, sheet_name)
                    print(f"  Reading sheet: {sheet_name}")
                else:
                    # Process all sheets
                    wb = openpyxl.load_workbook(file_path, data_only=True)
                    all_rows = []
                    for sheet in wb.sheetnames:
                        print(f"  Reading sheet: {sheet}")
                        sheet_rows = self.read_excel_file(file_path, sheet)
                        all_rows.extend(sheet_rows)
                    rows = all_rows
            except Exception as e:
                print(f"✗ Error reading Excel file: {e}")
                self.stats['errors'] += 1
                return
        else:
            print(f"✗ Unsupported file type: {file_ext}")
            self.stats['errors'] += 1
            return
        
        if not rows:
            print(f"  No rows found in file")
            return
        
        print(f"Found {len(rows)} rows")
        self.stats['total_posts'] += len(rows)
        
        for i, row in enumerate(rows, 1):
            if i % 10 == 0:
                print(f"  Progress: {i}/{len(rows)}")
            
            self.update_post_from_csv_row(row)
            
            # Rate limiting
            if delay > 0 and not self.dry_run:
                time.sleep(delay)
    
    def print_stats(self, output_file=None, error_report_file=None):
        """
        Print update statistics.
        
        Args:
            output_file: Optional file path to write not-found report
            error_report_file: Optional file path to write error report
        """
        print("\n" + "=" * 60)
        print("UPDATE STATISTICS")
        print("=" * 60)
        print(f"Total posts processed: {self.stats['total_posts']}")
        print(f"Successfully updated: {self.stats['updated']}")
        print(f"Skipped: {self.stats['skipped']}")
        print(f"  - Not found in WordPress: {self.stats['not_found']}")
        print(f"  - Other (no navigation, etc.): {self.stats['skipped'] - self.stats['not_found']}")
        print(f"Errors: {self.stats['errors']}")
        
        # Show not found posts
        if self.stats['not_found'] > 0:
            print(f"\n⚠ Posts NOT FOUND in WordPress: {self.stats['not_found']}")
            print("  First 10 not found posts:")
            for item in self.stats['not_found_list'][:10]:
                identifier = f"ID={item['post_id']}" if item['post_id'] else f"slug={item['post_slug']}"
                print(f"    - {identifier}: {item['title']}")
            if len(self.stats['not_found_list']) > 10:
                print(f"    ... and {len(self.stats['not_found_list']) - 10} more")
        
        if self.stats['errors_list']:
            print(f"\nErrors ({len(self.stats['errors_list'])}):")
            for error in self.stats['errors_list'][:10]:  # Show first 10
                print(f"  - {error}")
            if len(self.stats['errors_list']) > 10:
                print(f"  ... and {len(self.stats['errors_list']) - 10} more errors")
        
        # Write error report to file if requested
        if error_report_file and self.stats['errors_list']:
            try:
                import csv
                with open(error_report_file, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.writer(f)
                    writer.writerow(['Error Message'])
                    for error in self.stats['errors_list']:
                        writer.writerow([error])
                print(f"\n📄 Error report saved to: {error_report_file}")
            except Exception as e:
                print(f"\n⚠ Could not write error report: {e}")
        
        # Write not-found report to file if requested
        if output_file and self.stats['not_found_list']:
            try:
                import csv
                with open(output_file, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.DictWriter(f, fieldnames=['post_id', 'post_slug', 'title', 'navigation'])
                    writer.writeheader()
                    writer.writerows(self.stats['not_found_list'])
                print(f"\n📄 Not-found report saved to: {output_file}")
            except Exception as e:
                print(f"\n⚠ Could not write not-found report: {e}")


def main():
    parser = argparse.ArgumentParser(
        description='Batch update WordPress posts with navigation categories',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Dry run with CSV file (test without updating)
  python batch_update_wordpress_posts.py --site https://example.com \\
    --username admin --file data.csv --dry-run
  
  # Update posts from CSV file
  python batch_update_wordpress_posts.py --site https://example.com \\
    --username admin --file data.csv
  
  # Process Excel workbook (all sheets)
  python batch_update_wordpress_posts.py --site https://example.com \\
    --username admin --file data.xlsx
  
  # Process specific sheet in Excel workbook
  python batch_update_wordpress_posts.py --site https://example.com \\
    --username admin --file data.xlsx --sheet "Food & Drink"
  
  # Process multiple CSV files
  python batch_update_wordpress_posts.py --site https://example.com \\
    --username admin --file "foodchannel_*.csv"
  
  # Replace all categories (instead of adding)
  python batch_update_wordpress_posts.py --site https://example.com \\
    --username admin --file data.xlsx --replace

Note: You need to create an Application Password in WordPress:
  1. Go to Users > Your Profile
  2. Scroll to "Application Passwords"
  3. Create a new application password
  4. Use that password (not your regular password)
        """
    )
    
    parser.add_argument('--site', required=True,
                       help='WordPress site URL (e.g., https://example.com)')
    parser.add_argument('--username', required=True,
                       help='WordPress username')
    parser.add_argument('--app-password', required=True,
                       help='WordPress Application Password (create in Users > Profile)')
    parser.add_argument('--file', required=True,
                       help='CSV or Excel file(s) to process (supports glob patterns like "*.csv" or "*.xlsx")')
    parser.add_argument('--sheet', 
                       help='For Excel files: specific sheet name to process (default: all sheets)')
    parser.add_argument('--delay', type=float, default=0.5,
                       help='Delay between requests in seconds (default: 0.5)')
    parser.add_argument('--dry-run', action='store_true',
                       help='Test mode - don\'t actually update posts')
    parser.add_argument('--replace', action='store_true',
                       help='Replace all existing categories with navigation categories (default: add to existing)')
    parser.add_argument('--not-found-report',
                       help='Save not-found posts to CSV file (e.g., not_found_posts.csv)')
    parser.add_argument('--error-report',
                       help='Save errors to CSV file (e.g., errors.csv)')
    
    args = parser.parse_args()
    
    # Initialize updater
    # Default is to add to existing (add_to_existing=True)
    # Use --replace flag to replace all categories instead
    add_to_existing = not args.replace
    
    updater = WordPressUpdater(
        site_url=args.site,
        username=args.username,
        app_password=args.app_password,
        dry_run=args.dry_run,
        add_to_existing=add_to_existing
    )
    
    if args.dry_run:
        print("=" * 60)
        print("DRY RUN MODE - No posts will be updated")
        print("=" * 60)
    
    if add_to_existing:
        print("=" * 60)
        print("ADD MODE - Navigation categories will be ADDED to existing categories")
        print("=" * 60)
    else:
        print("=" * 60)
        print("REPLACE MODE - Navigation categories will REPLACE all existing categories")
        print("=" * 60)
    
    # Test connection
    if not updater.test_connection():
        print("\n✗ Failed to connect to WordPress site. Please check:")
        print("  - Site URL is correct")
        print("  - Username is correct")
        print("  - Application Password is correct (not regular password)")
        print("  - WordPress REST API is enabled")
        sys.exit(1)
    
    # Find files
    files = sorted(glob.glob(args.file))
    
    if not files:
        print(f"✗ No files found matching: {args.file}")
        sys.exit(1)
    
    print(f"\nFound {len(files)} file(s) to process")
    
    # Process each file
    for file_path in files:
        updater.process_file(file_path, delay=args.delay, sheet_name=args.sheet)
    
    # Print statistics
    updater.print_stats(output_file=args.not_found_report, error_report_file=args.error_report)
    
    if args.dry_run:
        print("\n" + "=" * 60)
        print("DRY RUN COMPLETE - No posts were actually updated")
        print("Remove --dry-run flag to perform actual updates")
        print("=" * 60)


if __name__ == '__main__':
    main()

