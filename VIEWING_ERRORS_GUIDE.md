# How to View Errors in WordPress Update Script

## Quick Answer

Errors are displayed in:
1. **Console output** (if running interactively)
2. **Log file** (if using `nohup` with redirection)
3. **Statistics summary** (at the end of the script)

---

## Method 1: View Errors in Log File

### If Running with `nohup` (EC2)

```bash
# SSH into EC2
ssh -i ~/Downloads/wordpress-updater-key.pem ec2-user@YOUR_EC2_IP

# View all errors
grep -i "error" ~/wordpress-update/update_log.txt

# View errors with context (5 lines before/after)
grep -i "error" ~/wordpress-update/update_log.txt -B 5 -A 5

# View last 50 lines (often contains recent errors)
tail -50 ~/wordpress-update/update_log.txt

# Watch for errors in real-time
tail -f ~/wordpress-update/update_log.txt | grep -i "error"
```

### Common Error Patterns

```bash
# Authentication errors
grep -i "401\|unauthorized\|authentication" update_log.txt

# Rate limiting
grep -i "429\|rate limit\|too many" update_log.txt

# Not found errors
grep -i "not found\|404" update_log.txt

# Connection errors
grep -i "connection\|timeout\|refused" update_log.txt

# All errors (comprehensive)
grep -iE "error|failed|exception|traceback" update_log.txt
```

---

## Method 2: View Errors in Statistics

The script prints error statistics at the end:

```bash
# View final statistics (includes error count)
tail -100 update_log.txt | grep -A 20 "UPDATE STATISTICS"

# Or if running interactively, errors are shown at the end
```

**Example output:**
```
UPDATE STATISTICS
============================================================
Total posts processed: 1000
Successfully updated: 950
Skipped: 50
Errors: 5

Errors (5):
  - Post 12345: 401 - Unauthorized
  - Post 12346: 404 - Not Found
  - Post 12347: Connection timeout
  - Post 12348: 500 - Internal Server Error
  - Post 12349: Invalid category name
```

---

## Method 3: View Errors in Real-Time

### Interactive Mode

If running interactively, errors appear immediately:

```bash
python3 batch_update_wordpress_posts.py \
  --site "https://foodchannel0.wpcomstaging.com" \
  --username "angela_foodchannel" \
  --app-password "YOUR_PASSWORD" \
  --file "csv_from_excel/foodchannel_*.csv"
```

**Errors will show as:**
```
  ✗ Post 12345: 401 - Unauthorized
  ✗ Post 12346: Connection timeout
  ✗ Error getting/creating category 'Invalid Name': 400 - Bad Request
```

### Watch Log File in Real-Time

```bash
# Watch log file and filter for errors
tail -f update_log.txt | grep --line-buffered -i "error\|failed\|✗"

# Or watch everything and look for errors
tail -f update_log.txt
```

---

## Method 4: Save Errors to Separate File

### Create Error Log

```bash
# Run script and save errors separately
python3 batch_update_wordpress_posts.py \
  --site "https://foodchannel0.wpcomstaging.com" \
  --username "angela_foodchannel" \
  --app-password "YOUR_PASSWORD" \
  --file "csv_from_excel/foodchannel_*.csv" \
  > update_log.txt 2>&1

# Extract errors to separate file
grep -iE "error|failed|exception|traceback" update_log.txt > errors_only.txt

# View errors
cat errors_only.txt
```

### For EC2 (Unattended)

```bash
# Run with nohup
nohup python3 batch_update_wordpress_posts.py \
  --site "https://foodchannel0.wpcomstaging.com" \
  --username "angela_foodchannel" \
  --app-password "YOUR_PASSWORD" \
  --file "csv_from_excel/foodchannel_*.csv" \
  > update_log.txt 2>&1 &

# Later, extract errors
cd ~/wordpress-update
grep -iE "error|failed|exception|traceback" update_log.txt > errors_only.txt
cat errors_only.txt
```

---

## Method 5: Enhanced Error Viewing Script

Create a helper script to view errors:

```bash
#!/bin/bash
# view_errors.sh

LOG_FILE="${1:-update_log.txt}"

echo "=== ERROR SUMMARY ==="
echo ""

echo "Total errors found:"
grep -icE "error|failed|exception|traceback" "$LOG_FILE"
echo ""

echo "=== ERROR TYPES ==="
echo ""
echo "Authentication errors (401):"
grep -ic "401\|unauthorized" "$LOG_FILE"
echo ""

echo "Not found errors (404):"
grep -ic "404\|not found" "$LOG_FILE"
echo ""

echo "Rate limiting (429):"
grep -ic "429\|rate limit" "$LOG_FILE"
echo ""

echo "Connection errors:"
grep -icE "connection|timeout|refused" "$LOG_FILE"
echo ""

echo "=== RECENT ERRORS (Last 20) ==="
grep -iE "error|failed|exception|traceback" "$LOG_FILE" | tail -20
```

**Usage:**
```bash
chmod +x view_errors.sh
./view_errors.sh update_log.txt
```

---

## Common Error Types and What They Mean

### 1. Authentication Errors (401)

**Error:**
```
✗ Post 12345: 401 - Unauthorized
```

**Meaning:** Invalid credentials or Application Password

**Solution:**
- Check Application Password is correct
- Verify username is correct
- Recreate Application Password if needed

**View:**
```bash
grep "401\|Unauthorized" update_log.txt
```

---

### 2. Not Found Errors (404)

**Error:**
```
✗ Post not found: ID=12345 (Post Title)
```

**Meaning:** Post doesn't exist in WordPress

**Solution:**
- Check post ID or slug is correct
- Verify post exists in WordPress
- Review not-found report

**View:**
```bash
grep "not found" update_log.txt -i
```

---

### 3. Rate Limiting (429)

**Error:**
```
429 - Too Many Requests
```

**Meaning:** Sending requests too fast

**Solution:**
- Increase `--delay` (e.g., `--delay 1.0`)
- Wait a few minutes and retry
- Process in smaller batches

**View:**
```bash
grep "429\|rate limit" update_log.txt -i
```

---

### 4. Connection Errors

**Error:**
```
Connection timeout
Connection refused
```

**Meaning:** Network or server issues

**Solution:**
- Check internet connection
- Verify WordPress site is accessible
- Retry later

**View:**
```bash
grep -iE "connection|timeout|refused" update_log.txt
```

---

### 5. Category Errors

**Error:**
```
Error getting/creating category 'Invalid Name': 400 - Bad Request
```

**Meaning:** Invalid category name or format

**Solution:**
- Check category name for invalid characters
- Verify category name format
- Review CSV for malformed category names

**View:**
```bash
grep "Error getting/creating category" update_log.txt
```

---

## Quick Error Check Commands

### All-in-One Error Check

```bash
# SSH into EC2
ssh -i ~/Downloads/wordpress-updater-key.pem ec2-user@YOUR_EC2_IP

cd ~/wordpress-update

# Quick error summary
echo "=== ERROR SUMMARY ==="
echo "Total errors: $(grep -icE 'error|failed|exception' update_log.txt)"
echo "401 errors: $(grep -ic '401\|unauthorized' update_log.txt)"
echo "404 errors: $(grep -ic '404\|not found' update_log.txt)"
echo "429 errors: $(grep -ic '429\|rate limit' update_log.txt)"
echo ""
echo "=== LAST 10 ERRORS ==="
grep -iE "error|failed|exception" update_log.txt | tail -10
```

### Check Specific Error Type

```bash
# Authentication errors
grep -i "401\|unauthorized" update_log.txt

# Rate limiting
grep -i "429\|rate limit" update_log.txt

# Not found
grep -i "not found" update_log.txt

# Connection issues
grep -iE "connection|timeout|refused" update_log.txt

# Category errors
grep -i "category" update_log.txt | grep -i "error"
```

---

## Viewing Errors by Post

### Find Errors for Specific Post

```bash
# Find all errors for post ID 12345
grep "Post 12345" update_log.txt | grep -i "error\|failed\|✗"
```

### List All Posts with Errors

```bash
# Extract post IDs with errors
grep -iE "error|failed|✗" update_log.txt | grep -oP "Post \d+" | sort -u
```

---

## Error Statistics in Final Report

The final report includes error statistics:

```bash
# View final report
cat final_report_*.txt

# Or check log for statistics
grep "UPDATE STATISTICS" update_log.txt -A 20
```

**Example:**
```
UPDATE STATISTICS
============================================================
Total posts processed: 20,353
Successfully updated: 19,850
Skipped: 503
  - Not found in WordPress: 245
  - Other (no navigation, etc.): 258
Errors: 5

Errors (5):
  - Post 12345: 401 - Unauthorized
  - Post 12346: 404 - Not Found
  - Post 12347: Connection timeout
  - Post 12348: 500 - Internal Server Error
  - Post 12349: Invalid category name
```

---

## Troubleshooting Tips

### No Errors Showing

**Check:**
1. Script is still running (may not have errors yet)
2. Errors are in different format (try case-insensitive search)
3. Log file location is correct

**Solution:**
```bash
# Check if script is running
ps aux | grep batch_update

# Check log file exists
ls -lh update_log.txt

# View last 100 lines
tail -100 update_log.txt
```

### Too Many Errors

**If you see many errors:**
1. Check for common pattern (e.g., all 401 errors = auth issue)
2. Stop script and fix root cause
3. Resume after fixing

**Stop script:**
```bash
kill $(pgrep -f batch_update_wordpress_posts)
```

---

## Best Practices

1. ✅ **Monitor errors in real-time** during first run
2. ✅ **Save errors to separate file** for easy review
3. ✅ **Check error statistics** at end of run
4. ✅ **Review common error patterns** to identify issues
5. ✅ **Fix root causes** before re-running

---

## Quick Reference

```bash
# View all errors
grep -iE "error|failed|exception" update_log.txt

# View last 20 errors
grep -iE "error|failed|exception" update_log.txt | tail -20

# Watch for errors in real-time
tail -f update_log.txt | grep --line-buffered -i "error\|failed\|✗"

# Save errors to file
grep -iE "error|failed|exception" update_log.txt > errors_only.txt

# View error statistics
grep "UPDATE STATISTICS" update_log.txt -A 20
```

---

**All errors are logged and can be viewed using these methods!**

