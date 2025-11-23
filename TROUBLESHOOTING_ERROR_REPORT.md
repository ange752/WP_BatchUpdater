# Troubleshooting: --error-report Not Recognized

## Issue

Getting error:
```
batch_update_wordpress_posts.py: error: unrecognized arguments: --error-report errors.csv
```

## Solutions

### Solution 1: Verify You're Running the Latest Version

The `--error-report` argument was added recently. Make sure you're using the updated script:

```bash
# Check if argument exists
python3 batch_update_wordpress_posts.py --help | grep error-report

# Should show:
#   --error-report ERROR_REPORT
#                         Save errors to CSV file (e.g., errors.csv)
```

### Solution 2: Check File Location

Make sure you're running the script from the correct directory:

```bash
# Check current directory
pwd

# Should be: /Users/angela/WordpressStuff

# Verify script exists
ls -la batch_update_wordpress_posts.py

# Check file modification time (should be recent)
stat batch_update_wordpress_posts.py
```

### Solution 3: Re-save the File

If using an IDE, make sure the file is saved:

1. Save the file in your editor
2. Verify the file was saved
3. Try running again

### Solution 4: Check Python Cache

Python might be using a cached `.pyc` file:

```bash
# Remove Python cache
find . -name "*.pyc" -delete
find . -name "__pycache__" -type d -exec rm -r {} +

# Try again
python3 batch_update_wordpress_posts.py --help | grep error-report
```

### Solution 5: Verify Script Content

Check that the argument is actually in the file:

```bash
# Search for the argument
grep "error-report" batch_update_wordpress_posts.py

# Should show:
#     parser.add_argument('--error-report',
#                        help='Save errors to CSV file (e.g., errors.csv)')
```

### Solution 6: Use Full Path

Try using the full path to the script:

```bash
python3 /Users/angela/WordpressStuff/batch_update_wordpress_posts.py \
  --site "https://foodchannel0.wpcomstaging.com" \
  --username "angela_foodchannel" \
  --app-password "YOUR_PASSWORD" \
  --file "csv_from_excel/foodchannel_*.csv" \
  --error-report errors.csv
```

## Quick Test

Test if the argument works:

```bash
# Test with help (should show error-report)
python3 batch_update_wordpress_posts.py --help | grep -A 2 "error-report"

# Test with dry-run (should accept the argument)
python3 batch_update_wordpress_posts.py \
  --site "https://foodchannel0.wpcomstaging.com" \
  --username "angela_foodchannel" \
  --app-password "YOUR_PASSWORD" \
  --file "csv_from_excel/foodchannel_Recipes.csv" \
  --error-report test_errors.csv \
  --dry-run
```

## If Still Not Working

### Option 1: Use Without Error Report

You can still run the script without `--error-report`. Errors will be shown in:
- Console output
- Log file (if using `nohup`)
- Final statistics

Then extract errors manually:

```bash
# Extract errors from log
grep -iE "error|failed|exception|✗" update_log.txt > errors.csv
```

### Option 2: Check Script Version

Verify you have the latest version:

```bash
# Check line count (should be ~664 lines)
wc -l batch_update_wordpress_posts.py

# Check for error-report argument
grep -n "error-report" batch_update_wordpress_posts.py

# Should show line 597
```

## Expected Behavior

When working correctly:

```bash
python3 batch_update_wordpress_posts.py \
  --site "https://foodchannel0.wpcomstaging.com" \
  --username "angela_foodchannel" \
  --app-password "YOUR_PASSWORD" \
  --file "csv_from_excel/foodchannel_*.csv" \
  --error-report errors.csv
```

**Should:**
- ✅ Accept the `--error-report` argument
- ✅ Run without errors
- ✅ Save errors to `errors.csv` at the end

## Verification

After running, check:

```bash
# Check if error report was created
ls -la errors.csv

# View errors
cat errors.csv
```

---

**Most likely cause:** File not saved or running old version. Try saving the file and running again!

