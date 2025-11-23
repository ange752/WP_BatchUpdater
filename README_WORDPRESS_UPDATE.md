# WordPress Batch Update Script

## Overview

The `batch_update_wordpress.py` script allows you to batch update WordPress posts with navigation categories from your CSV files.

## Prerequisites

1. **Python 3.6+**
2. **Install required package:**
   ```bash
   pip install requests
   ```

3. **WordPress Setup:**
   - WordPress REST API must be enabled (enabled by default in WordPress 4.7+)
   - You need a user account with permission to edit posts
   - **Recommended:** Create an Application Password for security

## Setting Up Application Passwords

For security, use Application Passwords instead of your main WordPress password:

1. Go to WordPress Admin → Users → Your Profile
2. Scroll down to "Application Passwords"
3. Enter a name (e.g., "CSV Batch Update")
4. Click "Add New Application Password"
5. Copy the generated password (you'll only see it once!)

## Usage

### 1. Test Connection (Dry Run)

First, test the connection without updating any posts:

```bash
python batch_update_wordpress.py \
  --site-url https://yoursite.com \
  --username your_username \
  --app-password xxxx-xxxx-xxxx-xxxx \
  --file foodchannel_Food_amp_Drink.csv \
  --dry-run
```

### 2. Update Posts from a Single CSV File

```bash
python batch_update_wordpress.py \
  --site-url https://yoursite.com \
  --username your_username \
  --app-password xxxx-xxxx-xxxx-xxxx \
  --file foodchannel_Food_amp_Drink.csv
```

### 3. Update Posts from All CSV Files

```bash
python batch_update_wordpress.py \
  --site-url https://yoursite.com \
  --username your_username \
  --app-password xxxx-xxxx-xxxx-xxxx \
  --all-files
```

### 4. Custom Options

```bash
python batch_update_wordpress.py \
  --site-url https://yoursite.com \
  --username your_username \
  --app-password xxxx-xxxx-xxxx-xxxx \
  --all-files \
  --batch-size 20 \
  --delay 2.0
```

## Command Line Options

| Option | Description | Required |
|--------|-------------|----------|
| `--site-url` | WordPress site URL | Yes |
| `--username` | WordPress username | Yes |
| `--app-password` | Application password (recommended) | Yes* |
| `--password` | Regular password (less secure) | Yes* |
| `--file` | Specific CSV file to process | Yes** |
| `--all-files` | Process all matching CSV files | Yes** |
| `--pattern` | File pattern (default: `foodchannel_*.csv`) | No |
| `--dry-run` | Test without updating | No |
| `--batch-size` | Posts per batch (default: 10) | No |
| `--delay` | Delay between batches in seconds (default: 1.0) | No |

*Either `--app-password` or `--password` is required
**Either `--file` or `--all-files` is required

## How It Works

1. **Reads CSV files** with navigation categories
2. **Finds WordPress posts** by:
   - Post ID (from `post_id` column)
   - Post slug (from `post_slug` column)
   - Post URL (from `link` column)
3. **Updates posts** with navigation categories as:
   - Custom field: `navigation_categories` (meta field)
   - Optionally as taxonomy terms (can be configured)

## CSV File Requirements

Your CSV files should have these columns:
- `navigation` - Semicolon-separated navigation categories
- `post_id` - WordPress post ID (preferred)
- `post_slug` - Post slug (fallback)
- `link` - Post URL (fallback)
- `title` - Post title (for display)

## Output

The script provides:
- Progress updates for each post
- Summary statistics per file
- Final summary with totals
- Error messages for failed updates

Example output:
```
Processing: foodchannel_Food_amp_Drink.csv
------------------------------------------------------------
  [1/269] ✓ Updated: When Pigs Fly: Maple Bacon Lollipops
  [2/269] ✓ Updated: Try a Taste
  ...
  
File summary:
  Total rows: 269
  Updated: 250
  Not found: 10
  Errors: 2
  Skipped (no navigation): 7
```

## Troubleshooting

### Connection Failed
- Check that the site URL is correct
- Verify username and password
- Ensure WordPress REST API is enabled
- Check if your site requires SSL

### Posts Not Found
- Verify post IDs/slugs in CSV match WordPress
- Check if posts exist and are published
- Ensure you have permission to view/edit the posts

### Rate Limiting
If you get rate limit errors:
- Increase `--delay` (e.g., `--delay 2.0`)
- Decrease `--batch-size` (e.g., `--batch-size 5`)

### Permission Errors
- Ensure your user account has `edit_posts` capability
- Check if you're trying to update posts you don't own
- Verify Application Password has correct permissions

## Security Notes

1. **Never commit passwords to version control**
2. **Use Application Passwords** instead of main password
3. **Use environment variables** for sensitive data:
   ```bash
   export WP_USERNAME="your_username"
   export WP_APP_PASSWORD="xxxx-xxxx-xxxx-xxxx"
   
   python batch_update_wordpress.py \
     --site-url https://yoursite.com \
     --username "$WP_USERNAME" \
     --app-password "$WP_APP_PASSWORD" \
     --all-files
   ```

## Advanced: Using as Custom Taxonomy

To store navigation categories as taxonomy terms instead of custom fields, you'll need to:

1. Register a custom taxonomy in WordPress (via theme or plugin)
2. Modify the script to use `update_post_taxonomy()` instead of `update_post_custom_field()`

## Example: Register Custom Taxonomy

Add to your theme's `functions.php`:

```php
function register_navigation_taxonomy() {
    register_taxonomy('nav_category', 'post', array(
        'hierarchical' => false,
        'labels' => array(
            'name' => 'Navigation Categories',
            'singular_name' => 'Navigation Category'
        ),
        'show_ui' => true,
        'show_in_rest' => true,
    ));
}
add_action('init', 'register_navigation_taxonomy');
```

Then modify the script to use taxonomy instead of custom field.

