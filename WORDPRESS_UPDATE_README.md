# WordPress Batch Update Script

This script allows you to batch update WordPress posts with navigation categories from your CSV files.

## Prerequisites

1. **WordPress Application Password**
   - Go to WordPress Admin → Users → Your Profile
   - Scroll to "Application Passwords" section
   - Create a new application password (give it a name like "Batch Updater")
   - **Copy the password immediately** - you won't see it again!
   - Use this password (NOT your regular WordPress password)

2. **WordPress REST API**
   - Should be enabled by default on WordPress 4.7+
   - Test by visiting: `https://yoursite.com/wp-json/wp/v2/posts`

3. **Python Requirements**
   ```bash
   pip install requests
   ```

## Usage

### Basic Usage

```bash
python batch_update_wordpress_posts.py \
  --site https://yoursite.com \
  --username your_username \
  --app-password your_application_password \
  --csv-file foodchannel_Food_amp_Drink.csv
```

### Dry Run (Test First!)

**ALWAYS test with --dry-run first!**

```bash
python batch_update_wordpress_posts.py \
  --site https://yoursite.com \
  --username your_username \
  --app-password your_application_password \
  --csv-file foodchannel_Food_amp_Drink.csv \
  --dry-run
```

This will show you what would be updated without actually making changes.

### Process Multiple Files

```bash
python batch_update_wordpress_posts.py \
  --site https://yoursite.com \
  --username your_username \
  --app-password your_application_password \
  --csv-file "foodchannel_*.csv"
```

### Adjust Rate Limiting

If you get rate-limited or want to be more careful:

```bash
python batch_update_wordpress_posts.py \
  --site https://yoursite.com \
  --username your_username \
  --app-password your_application_password \
  --csv-file data.csv \
  --delay 1.0  # Wait 1 second between requests
```

## CSV File Format

Your CSV file should have these columns:

- `post_id` or `post_slug`: To identify the post
- `navigation`: Semicolon-separated list of categories (e.g., "Beef; Thanksgiving; 30 minutes or less")

Example:
```csv
post_id,post_slug,navigation,title
123,my-post-slug,"Beef; Thanksgiving; 30 minutes or less",My Post Title
```

## How It Works

1. **Reads CSV files** with navigation categories
2. **Finds posts** by ID or slug
3. **Creates categories** if they don't exist in WordPress
4. **Updates posts** with the navigation categories
5. **Rate limits** requests to avoid overwhelming the server

## Safety Features

- **Dry-run mode**: Test without making changes
- **Rate limiting**: Configurable delay between requests
- **Error handling**: Continues processing even if some posts fail
- **Detailed logging**: Shows what's being updated
- **Statistics**: Summary of updates, skips, and errors

## Example Output

```
✓ Connected to WordPress site: https://yoursite.com
  Logged in as: Admin User

Processing CSV file: foodchannel_Food_amp_Drink.csv
Found 269 rows
  Progress: 10/269
  Updating post 123 (my-post-slug): ['Beef', 'Thanksgiving', '30 minutes or less']
  Updating post 124 (another-slug): ['Chicken', 'Breakfast']
  ...

============================================================
UPDATE STATISTICS
============================================================
Total posts processed: 269
Successfully updated: 250
Skipped: 15
Errors: 4
```

## Troubleshooting

### "Connection failed" or "401 Unauthorized"
- Check that you're using an **Application Password**, not your regular password
- Verify the username is correct
- Make sure Application Passwords are enabled in WordPress

### "Post not found"
- Verify the `post_id` or `post_slug` in your CSV matches WordPress
- Check that the post exists and is published

### "Rate limited" or "Too many requests"
- Increase the `--delay` parameter (e.g., `--delay 2.0`)
- Process files in smaller batches

### Categories not appearing
- Check that the category names match exactly
- Verify you have permission to create categories
- Check WordPress error logs

## Security Notes

- **Never commit** your Application Password to version control
- Use environment variables for sensitive data:
  ```bash
  export WP_PASSWORD="your_app_password"
  python batch_update_wordpress_posts.py ... --app-password "$WP_PASSWORD"
  ```
- Consider using a dedicated WordPress user with limited permissions
- Test on a staging site first

## Advanced Usage

### Using Environment Variables

```bash
export WP_SITE="https://yoursite.com"
export WP_USER="your_username"
export WP_PASS="your_app_password"

python batch_update_wordpress_posts.py \
  --site "$WP_SITE" \
  --username "$WP_USER" \
  --app-password "$WP_PASS" \
  --csv-file data.csv
```

### Processing Specific Files

```bash
# Process only large files
python batch_update_wordpress_posts.py ... --csv-file "foodchannel_Food_News.csv"

# Process all except uncategorized
python batch_update_wordpress_posts.py ... --csv-file "foodchannel_*.csv"
# (Then manually exclude foodchannel_Uncategorized.csv)
```

## Next Steps

1. **Test with dry-run** on a single CSV file
2. **Review the output** to ensure it looks correct
3. **Run on a small batch** (one file) without dry-run
4. **Verify in WordPress** that categories were added correctly
5. **Process remaining files** once confident

## Support

If you encounter issues:
1. Check the error messages in the output
2. Verify your CSV format matches the expected structure
3. Test the WordPress REST API directly: `https://yoursite.com/wp-json/wp/v2/posts`
4. Check WordPress error logs
