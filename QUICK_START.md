# Quick Start Guide

## 🚀 Fast Track (You've Already Done Most of This!)

### Current Status ✅
- ✅ XML converted to CSV
- ✅ Navigation categories added (97% match rate)
- ✅ CSV files cleaned and ready (291 files)
- ✅ WordPress connection tested and working

### Next Steps (Just Do This!)

#### 1. Test with Dry Run
```bash
python batch_update_wordpress_posts.py \
  --site "https://foodchannel0.wpcomstaging.com" \
  --username "angela_foodchannel" \
  --app-password "3QVz 2HT4 SInk wtD6 zu3R PzfM" \
  --file "csv_from_excel/foodchannel_Food_amp_Drink.csv" \
  --dry-run
```

#### 2. Test with 1 Real Post
```bash
# Create test file
python3 -c "
import csv
with open('csv_from_excel/foodchannel_Food_amp_Drink.csv', 'r') as f:
    reader = csv.DictReader(f)
    rows = [next(reader)]
with open('test_one.csv', 'w', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)
"

# Update 1 post
python batch_update_wordpress_posts.py \
  --site "https://foodchannel0.wpcomstaging.com" \
  --username "angela_foodchannel" \
  --app-password "3QVz 2HT4 SInk wtD6 zu3R PzfM" \
  --file test_one.csv
```

#### 3. Verify in WordPress
- Go to the test post
- Check categories were added
- Verify no duplicates

#### 4. Full Update (All Posts)
```bash
python batch_update_wordpress_posts.py \
  --site "https://foodchannel0.wpcomstaging.com" \
  --username "angela_foodchannel" \
  --app-password "3QVz 2HT4 SInk wtD6 zu3R PzfM" \
  --file "csv_from_excel/foodchannel_*.csv" \
  --not-found-report not_found_posts.csv
```

---

## 📋 Process Flow

```
XML Export
    ↓
Convert to CSV (xml_to_csv.py)
    ↓
Add Navigation Categories (add_navigation_categories_improved.py)
    ↓
Split by Category (optional) (split_csv_by_category.py)
    ↓
Convert Excel to CSV (optional) (convert_excel_to_csv.py)
    ↓
Test WordPress Connection (test_wordpress_connection.py)
    ↓
Test with Dry Run (batch_update_wordpress_posts.py --dry-run)
    ↓
Test with 1 Post (batch_update_wordpress_posts.py)
    ↓
Full Update (batch_update_wordpress_posts.py)
    ↓
Verify in WordPress
    ↓
Review Not-Found Report
```

---

## ⚙️ Key Features

### Default Behavior
- ✅ **ADD mode** - Adds navigation categories to existing (doesn't replace)
- ✅ **Auto-creates categories** - Creates WordPress categories if they don't exist
- ✅ **Prevents duplicates** - Automatically skips categories that already exist
- ✅ **Tracks not-found posts** - Reports posts that don't exist in WordPress

### Options
- `--dry-run` - Test without making changes
- `--replace` - Replace all categories (instead of adding)
- `--not-found-report` - Save missing posts to CSV file
- `--delay` - Seconds between requests (default: 0.5)

---

## 📊 What to Expect

### Statistics Output
```
Total posts processed: 20,351
Successfully updated: 19,850
Skipped: 501
  - Not found in WordPress: 450
  - Other (no navigation, etc.): 51
Errors: 0
```

### Processing Time
- **~20,000 posts:** 2-4 hours (with 0.5s delay)
- **Per post:** ~0.5 seconds
- **Rate:** ~120 posts/minute

---

## 🔍 Verification Checklist

After update, verify:
- [ ] Categories created in WordPress (Posts → Categories)
- [ ] Sample posts have correct categories
- [ ] No duplicate categories on posts
- [ ] Not-found posts reviewed
- [ ] Statistics match expectations

---

## 🆘 Need Help?

1. **Connection issues:** See `CREATE_APPLICATION_PASSWORD.md`
2. **Testing:** See `TESTING_GUIDE.md`
3. **Duplicates:** See `DUPLICATE_CATEGORY_HANDLING.md`
4. **Full process:** See `STEP_BY_STEP_GUIDE.md`

