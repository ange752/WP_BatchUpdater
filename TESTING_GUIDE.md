# Testing Guide for WordPress Batch Update

## Step-by-Step Testing Process

### Step 1: Test WordPress Connection

First, verify you can connect to WordPress:

```bash
python test_wordpress_connection.py \
  --site https://yoursite.com \
  --username your_username \
  --app-password your_application_password
```

**Expected output:**
```
✓ REST API is available
✓ Authentication successful
✓ Logged in as: Your Name
✓ Can read posts
✓ Can access categories
✓ All tests passed! Ready to update posts.
```

### Step 2: Create a Test CSV File

Create a small test file with just 1-2 posts:

```bash
# Create test file from one of your CSV files
head -3 csv_from_excel/foodchannel_Food_amp_Drink.csv > test_posts.csv
```

Or manually create `test_posts.csv`:
```csv
navigation,post_id,post_slug,title
"Beef; Thanksgiving",123,my-test-post,Test Post Title
```

### Step 3: Dry Run (Test Without Updating)

**This is the most important step!** Test without making any changes:

```bash
python batch_update_wordpress_posts.py \
  --site https://yoursite.com \
  --username your_username \
  --app-password your_application_password \
  --file test_posts.csv \
  --dry-run
```

**What to look for:**
- ✓ Connection successful
- ✓ Posts found
- ✓ Categories identified
- ✓ [DRY RUN] messages (no actual updates)

**Expected output:**
```
============================================================
DRY RUN MODE - No posts will be updated
============================================================
✓ Connected to WordPress site: https://yoursite.com
  Logged in as: Your Name

Processing CSV file: test_posts.csv
Found 2 rows
  [DRY RUN] Would update post 123 with categories: ['Beef', 'Thanksgiving']
  [DRY RUN] Would update post 124 with categories: ['Chicken', 'Breakfast']

============================================================
UPDATE STATISTICS
============================================================
Total posts processed: 2
Successfully updated: 2
Skipped: 0
Errors: 0
```

### Step 4: Test with One Real Post

If dry-run looks good, test with ONE real post:

```bash
# Create single-post test file
head -2 csv_from_excel/foodchannel_Food_amp_Drink.csv > test_one_post.csv

# Run WITHOUT dry-run (this will actually update!)
python batch_update_wordpress_posts.py \
  --site https://yoursite.com \
  --username your_username \
  --app-password your_application_password \
  --file test_one_post.csv
```

**Then verify in WordPress:**
1. Go to WordPress Admin → Posts
2. Find the test post
3. Check that categories were added correctly
4. Verify categories exist in WordPress → Posts → Categories

### Step 5: Test with Small Batch

If single post works, test with a small batch (5-10 posts):

```bash
# Create small batch file
head -11 csv_from_excel/foodchannel_Food_amp_Drink.csv > test_batch.csv

python batch_update_wordpress_posts.py \
  --site https://yoursite.com \
  --username your_username \
  --app-password your_application_password \
  --file test_batch.csv
```

### Step 6: Full Run

Once everything looks good, run on all files:

```bash
python batch_update_wordpress_posts.py \
  --site https://yoursite.com \
  --username your_username \
  --app-password your_application_password \
  --file "csv_from_excel/foodchannel_*.csv"
```

## Quick Test Script

Save this as `quick_test.sh`:

```bash
#!/bin/bash

# Configuration
SITE="https://yoursite.com"
USERNAME="your_username"
APP_PASSWORD="your_application_password"

echo "=== Step 1: Testing Connection ==="
python test_wordpress_connection.py \
  --site "$SITE" \
  --username "$USERNAME" \
  --app-password "$APP_PASSWORD"

if [ $? -ne 0 ]; then
  echo "Connection test failed!"
  exit 1
fi

echo ""
echo "=== Step 2: Creating Test File ==="
head -3 csv_from_excel/foodchannel_Food_amp_Drink.csv > test_posts.csv
echo "Created test_posts.csv with 2 test posts"

echo ""
echo "=== Step 3: Dry Run Test ==="
python batch_update_wordpress_posts.py \
  --site "$SITE" \
  --username "$USERNAME" \
  --app-password "$APP_PASSWORD" \
  --file test_posts.csv \
  --dry-run

echo ""
echo "=== Test Complete ==="
echo "If dry-run looks good, you can run without --dry-run to actually update"
```

Make it executable:
```bash
chmod +x quick_test.sh
./quick_test.sh
```

## What to Check

### ✅ Good Signs:
- Connection successful
- Posts found by ID or slug
- Categories identified correctly
- No errors in output
- Statistics show successful updates

### ⚠️ Warning Signs:
- "Post not found" errors (check post_id/post_slug in CSV)
- "Authentication failed" (check Application Password)
- "Cannot create category" (check permissions)
- Rate limiting errors (increase --delay)

## Troubleshooting

### "Post not found"
- Verify `post_id` or `post_slug` in CSV matches WordPress
- Check that posts are published (not draft)
- Try finding post manually in WordPress

### "Authentication failed"
- Make sure you're using Application Password, not regular password
- Verify username is correct
- Check Application Password was created correctly

### "Cannot create category"
- Verify user has permission to create categories
- Check WordPress REST API is enabled
- Try creating a category manually in WordPress first

### Rate Limiting
- Increase delay: `--delay 2.0`
- Process smaller batches
- Check server logs for rate limit errors

## Safety Checklist

Before running on all files:

- [ ] Connection test passed
- [ ] Dry-run completed successfully
- [ ] Tested with 1 post - verified in WordPress
- [ ] Tested with small batch - verified in WordPress
- [ ] Verified categories are correct
- [ ] Have backup of WordPress site
- [ ] Ready to process all files

## Example Test Output

```
============================================================
DRY RUN MODE - No posts will be updated
============================================================
✓ Connected to WordPress site: https://yoursite.com
  Logged in as: Admin User

Processing CSV file: test_posts.csv
Found 2 rows
  Progress: 2/2
  [DRY RUN] Would add to post 123 (my-post-slug) categories: ['Beef', 'Thanksgiving']
    Existing categories: Food, Recipes
  [DRY RUN] Would set post 124 (another-slug) categories: ['Chicken', 'Breakfast']

============================================================
UPDATE STATISTICS
============================================================
Total posts processed: 2
Successfully updated: 2
Skipped: 0
Errors: 0
```

