# Complete Step-by-Step Process Guide

## Overview

This guide walks you through the entire process of:
1. Converting XML to CSV with navigation categories
2. Splitting by category
3. Converting to Excel
4. Updating WordPress posts

---

## Part 1: Initial Setup

### Step 1: Install Python Dependencies

```bash
cd /Users/angela/WordpressStuff
pip install -r requirements.txt
```

**Required packages:**
- `requests` - For WordPress REST API
- `openpyxl` - For Excel file handling

### Step 2: Prepare Your Files

- ✅ `foodchanneloriginal.WordPress.2025-11-18.xml` - Your WordPress export
- ✅ `foodchannel_nav.csv` - Navigation categories file

---

## Part 2: Convert XML to CSV

### Step 3: Convert XML to CSV

```bash
python xml_to_csv.py foodchanneloriginal.WordPress.2025-11-18.xml \
  foodchanneloriginal.WordPress.2025-11-18.csv \
  --root-tag item
```

**What this does:**
- Reads WordPress XML export
- Converts to CSV format
- Cleans HTML content
- Extracts images
- Generates summaries

**Output:** `foodchanneloriginal.WordPress.2025-11-18.csv`

### Step 4: Verify CSV Output

```bash
# Check row count
wc -l foodchanneloriginal.WordPress.2025-11-18.csv

# Check headers
head -1 foodchanneloriginal.WordPress.2025-11-18.csv
```

**Expected:** ~20,000+ rows with all columns

---

## Part 3: Add Navigation Categories

### Step 5: Add Navigation Categories to CSV

```bash
python add_navigation_categories_improved.py \
  foodchanneloriginal.WordPress.2025-11-18.csv \
  -n foodchannel_nav.csv
```

**What this does:**
- Analyzes content, title, and excerpt
- Matches to navigation categories
- Adds `navigation` column as first column
- Uses improved matching algorithm (97% match rate)

**Output:** Updated CSV with `navigation` column

### Step 6: Process All CSV Files (if split by category)

If you've split the CSV by category, process all files:

```bash
python batch_add_navigation_improved.py
```

**What this does:**
- Processes all `foodchannel_*.csv` files
- Adds navigation categories to each
- Updates files in place

---

## Part 4: Split by Category (Optional)

### Step 7: Split CSV by Category

```bash
python split_csv_by_category.py foodchanneloriginal.WordPress.2025-11-18.csv
```

**What this does:**
- Creates separate CSV file for each category
- Names files: `foodchannel_[category_name].csv`

**Output:** 290+ separate CSV files

### Step 8: Rename Files (if needed)

```bash
# Files are automatically named correctly
# No action needed
```

---

## Part 5: Convert to Excel (Optional)

### Step 9: Convert Excel to CSV (if starting from Excel)

If you have an Excel workbook and want CSV files:

```bash
python convert_excel_to_csv.py foodchannel_all_with_navigation_clean.xlsx \
  -o csv_from_excel/ \
  --verify
```

**What this does:**
- Converts each Excel sheet to CSV
- Preserves navigation column with semicolons
- Verifies format is correct

**Output:** CSV files in `csv_from_excel/` directory

### Step 10: Combine CSV Files to Excel (if needed)

If you want one Excel file with multiple sheets:

```bash
python combine_csvs_to_excel_clean.py \
  -p "foodchannel_*.csv" \
  -o foodchannel_all_with_navigation.xlsx
```

**What this does:**
- Combines all CSV files into one Excel workbook
- Each CSV becomes a separate sheet
- Ready for Google Sheets import

---

## Part 6: Prepare for WordPress Update

### Step 11: Create WordPress Application Password

1. Go to: `https://foodchannel0.wpcomstaging.com/wp-admin`
2. Click **Users** → **Your Profile**
3. Scroll to **Application Passwords** section
4. Enter name: `Batch Updater`
5. Click **Add New Application Password**
6. **Copy the password immediately** (shown only once!)

### Step 12: Test WordPress Connection

```bash
python test_wordpress_connection.py \
  --site "https://foodchannel0.wpcomstaging.com" \
  --username "angela_foodchannel" \
  --app-password "YOUR_APPLICATION_PASSWORD"
```

**Expected output:**
```
✓ REST API is available
✓ Authentication successful
✓ Logged in as: angela smith
✓ Can read posts
✓ Can access categories
✓ All tests passed!
```

---

## Part 7: Test WordPress Update

### Step 13: Create Test File

```bash
# Create test file with 2 posts
python3 -c "
import csv
with open('csv_from_excel/foodchannel_Food_amp_Drink.csv', 'r', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    rows = []
    for i, row in enumerate(reader):
        if i < 2:
            rows.append(row)
        else:
            break
with open('test_posts.csv', 'w', newline='', encoding='utf-8') as f:
    if rows:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
        print(f'Created test_posts.csv with {len(rows)} rows')
"
```

### Step 14: Dry Run Test

```bash
python batch_update_wordpress_posts.py \
  --site "https://foodchannel0.wpcomstaging.com" \
  --username "angela_foodchannel" \
  --app-password "YOUR_APPLICATION_PASSWORD" \
  --file test_posts.csv \
  --dry-run
```

**What to check:**
- ✅ Connection successful
- ✅ Posts found
- ✅ Categories identified correctly
- ✅ No errors

**Expected output:**
```
✓ Connected to WordPress site
ADD MODE - Navigation categories will be ADDED to existing categories
  Adding to categories for post 123: ['Pork', 'Breakfast']
    Existing categories: Food & Drink
    Adding 2 new categories
  [DRY RUN] Would add to post 123 categories: ['Pork', 'Breakfast']
```

### Step 15: Test with 1 Real Post

```bash
# Create single-post test
head -2 csv_from_excel/foodchannel_Food_amp_Drink.csv > test_one.csv

# Run WITHOUT dry-run
python batch_update_wordpress_posts.py \
  --site "https://foodchannel0.wpcomstaging.com" \
  --username "angela_foodchannel" \
  --app-password "YOUR_APPLICATION_PASSWORD" \
  --file test_one.csv
```

**Then verify in WordPress:**
1. Go to WordPress Admin → Posts
2. Find the test post
3. Check that categories were added correctly
4. Verify no duplicate categories

---

## Part 8: Full WordPress Update

### Step 16: Update All Posts

Once testing is successful:

```bash
python batch_update_wordpress_posts.py \
  --site "https://foodchannel0.wpcomstaging.com" \
  --username "angela_foodchannel" \
  --app-password "YOUR_APPLICATION_PASSWORD" \
  --file "csv_from_excel/foodchannel_*.csv" \
  --not-found-report not_found_posts.csv \
  --delay 0.5
```

**What this does:**
- Processes all CSV files matching the pattern
- Updates each post with navigation categories
- Adds to existing categories (default behavior)
- Creates categories if they don't exist
- Tracks posts not found
- Saves not-found report

**Options:**
- `--dry-run` - Test without updating (use first!)
- `--replace` - Replace all categories (instead of adding)
- `--not-found-report` - Save missing posts to CSV
- `--delay` - Seconds between requests (default: 0.5)

### Step 17: Monitor Progress

The script will show:
- Progress for each file
- Posts being updated
- Categories being added/skipped
- Final statistics

**Example output:**
```
Processing CSV file: foodchannel_Food_amp_Drink.csv
Found 269 rows
  Progress: 10/269
  Adding to categories for post 14785: ['Pork', 'Breakfast']
    Skipping 1 duplicate categories: Food & Drink
    Adding 1 new categories
    ✓ Updated: 3 total categories (1 new, 1 already existed - skipped)
```

### Step 18: Review Results

**Check statistics:**
```
============================================================
UPDATE STATISTICS
============================================================
Total posts processed: 20,351
Successfully updated: 19,850
Skipped: 501
  - Not found in WordPress: 450
  - Other (no navigation, etc.): 51
Errors: 0
```

**Review not-found report:**
```bash
# Check which posts weren't found
cat not_found_posts.csv | head -20
```

---

## Part 9: Verification

### Step 19: Verify in WordPress

1. **Check Categories:**
   - Go to Posts → Categories
   - Verify new categories were created
   - Check category counts

2. **Check Sample Posts:**
   - Open a few posts
   - Verify navigation categories are present
   - Check no duplicate categories

3. **Check Not-Found Posts:**
   - Review `not_found_posts.csv`
   - Determine if posts need to be created
   - Check for typos in post IDs/slugs

### Step 20: Handle Not-Found Posts

**Options:**
1. **Create missing posts** in WordPress
2. **Fix post IDs/slugs** in CSV and re-run
3. **Skip them** if they're not needed

---

## Quick Reference Commands

### Complete Workflow (All Steps)

```bash
# 1. Convert XML to CSV
python xml_to_csv.py foodchanneloriginal.WordPress.2025-11-18.xml \
  foodchanneloriginal.WordPress.2025-11-18.csv --root-tag item

# 2. Add navigation categories
python add_navigation_categories_improved.py \
  foodchanneloriginal.WordPress.2025-11-18.csv -n foodchannel_nav.csv

# 3. Split by category (optional)
python split_csv_by_category.py foodchanneloriginal.WordPress.2025-11-18.csv

# 4. Convert Excel to CSV (if needed)
python convert_excel_to_csv.py foodchannel_all_with_navigation_clean.xlsx -o csv_from_excel/

# 5. Test connection
python test_wordpress_connection.py \
  --site "https://foodchannel0.wpcomstaging.com" \
  --username "angela_foodchannel" \
  --app-password "YOUR_APP_PASSWORD"

# 6. Test with dry-run
python batch_update_wordpress_posts.py \
  --site "https://foodchannel0.wpcomstaging.com" \
  --username "angela_foodchannel" \
  --app-password "YOUR_APP_PASSWORD" \
  --file test_posts.csv --dry-run

# 7. Full update
python batch_update_wordpress_posts.py \
  --site "https://foodchannel0.wpcomstaging.com" \
  --username "angela_foodchannel" \
  --app-password "YOUR_APP_PASSWORD" \
  --file "csv_from_excel/foodchannel_*.csv" \
  --not-found-report not_found_posts.csv
```

---

## Troubleshooting

### Common Issues

**1. "Authentication failed"**
- ✅ Use Application Password, not regular password
- ✅ Verify username is correct
- ✅ Check Application Password was copied correctly

**2. "Post not found"**
- ✅ Verify post_id or post_slug in CSV matches WordPress
- ✅ Check posts are published (not draft)
- ✅ Review not-found report

**3. "Rate limited"**
- ✅ Increase `--delay` to 1.0 or 2.0
- ✅ Process smaller batches
- ✅ Check server logs

**4. "Categories not appearing"**
- ✅ Check user has permission to create categories
- ✅ Verify categories were created (Posts → Categories)
- ✅ Check WordPress error logs

---

## File Structure

```
WordpressStuff/
├── foodchanneloriginal.WordPress.2025-11-18.xml    # Source XML
├── foodchannel_nav.csv                              # Navigation categories
├── foodchanneloriginal.WordPress.2025-11-18.csv    # Main CSV
├── csv_from_excel/                                  # CSV files (291 files)
│   ├── foodchannel_Food_amp_Drink.csv
│   ├── foodchannel_Food_News.csv
│   └── ...
├── not_found_posts.csv                              # Posts not found (generated)
└── Scripts:
    ├── xml_to_csv.py
    ├── add_navigation_categories_improved.py
    ├── batch_update_wordpress_posts.py
    ├── test_wordpress_connection.py
    └── ...
```

---

## Time Estimates

- **XML to CSV conversion:** 2-5 minutes
- **Add navigation categories:** 5-10 minutes (for all files)
- **WordPress update (20,000 posts):** 2-4 hours (with 0.5s delay)
- **Testing:** 10-15 minutes

---

## Safety Checklist

Before full update:
- [ ] Tested connection
- [ ] Tested with dry-run
- [ ] Tested with 1 real post
- [ ] Verified categories are correct
- [ ] Have backup of WordPress site
- [ ] Reviewed not-found posts
- [ ] Ready to process all files

---

## Next Steps After Update

1. **Review categories** in WordPress
2. **Check sample posts** to verify categories
3. **Handle not-found posts** (create or fix)
4. **Monitor for errors** in WordPress logs
5. **Archive CSV files** for reference

