# Final Reports Guide

## Overview

After the batch update script completes, several reports are generated to help you review the results.

---

## Reports Generated

### 1. Final Summary Report (Text File)

**Filename:** `final_report_YYYYMMDD_HHMMSS.txt`  
**Example:** `final_report_20250118_143022.txt`

**Contains:**
- Execution summary (date, time, site, username)
- Mode (DRY RUN or LIVE UPDATE)
- Total files and batches processed
- Total time elapsed
- Complete statistics:
  - Total posts processed
  - Successfully updated
  - Skipped (with breakdown)
  - Errors
  - Success rate percentage
- Batch breakdown

**Location:** Same directory where script was run

**Example:**
```
======================================================================
WORDPRESS BATCH UPDATE - FINAL REPORT
======================================================================
Generated: 2025-01-18 14:30:22
Site: https://foodchannel0.wpcomstaging.com
Username: angela_foodchannel
Mode: LIVE UPDATE
File pattern: csv_from_excel/foodchannel_*.csv
Batch size: 50

======================================================================
SUMMARY
======================================================================
Total files processed: 291
Total batches: 6
Total time elapsed: 5h 42m (5.70 hours)

======================================================================
STATISTICS
======================================================================
Total posts processed: 20,353
Successfully updated: 19,850
Skipped: 503
  - Not found in WordPress: 245
  - Other (no navigation, etc.): 258
Errors: 0

Success rate: 97.5%

======================================================================
BATCH BREAKDOWN
======================================================================
Processed 6 batches of up to 50 files each
```

---

### 2. Not-Found Posts Report (CSV File)

**Filename:** `not_found_batchX_fileY.csv` (if using `--not-found-report`)

**Contains:**
- `post_id`: Post ID from CSV (if available)
- `post_slug`: Post slug from CSV (if available)
- `title`: Post title
- `navigation`: Navigation categories that were supposed to be added

**Purpose:** Lists all posts that couldn't be found in WordPress (by ID or slug)

**Location:** Same directory where script was run

**Example:**
```csv
post_id,post_slug,title,navigation
91891,,Old Recipe Title,"Casseroles; Chicken; Main Dishes"
,old-slug,Another Post,"Desserts; Baking"
```

**Note:** If you use `--not-found-report "not_found"`, you'll get separate files for each batch/file:
- `not_found_batch1_file1.csv`
- `not_found_batch1_file2.csv`
- etc.

---

### 3. Console Output / Log File

**Filename:** `update_log.txt` (if using `nohup` with redirection)

**Contains:**
- Real-time progress updates
- Per-file processing status
- Batch summaries
- Error messages
- Final statistics

**Location:** Same directory where script was run

**How to view:**
```bash
# View entire log
cat update_log.txt

# View last 50 lines
tail -50 update_log.txt

# Search for errors
grep "Error" update_log.txt

# Search for statistics
grep "STATISTICS" update_log.txt -A 10
```

---

## What Gets Saved Automatically

### ✅ Always Saved

1. **Final Summary Report** - `final_report_*.txt`
   - Created automatically at the end
   - Contains complete statistics and summary

2. **Console Output** - If redirected to file
   - All output from the script
   - Useful for debugging

### 📋 Optional (Requires Flags)

1. **Not-Found Reports** - Only if `--not-found-report` is specified
   - CSV files with posts that weren't found
   - Separate file per batch/file

---

## Finding Your Reports

### On Local Machine

```bash
# List all final reports
ls -lt final_report_*.txt

# View most recent report
cat $(ls -t final_report_*.txt | head -1)

# List not-found reports
ls -lt not_found_*.csv
```

### On EC2 Instance

```bash
# SSH into EC2 first, then:
cd ~/wordpress-update

# List all reports
ls -lt *.txt *.csv

# View final report
cat final_report_*.txt

# Download to local machine (from your local terminal)
scp -i ~/Downloads/wordpress-updater-key.pem \
  ec2-user@YOUR_IP:~/wordpress-update/final_report_*.txt ./
```

---

## Report Contents Explained

### Statistics Breakdown

| Statistic | Meaning |
|-----------|---------|
| **Total posts processed** | All posts read from CSV files |
| **Successfully updated** | Posts that were found and updated |
| **Skipped** | Posts that weren't updated |
| **Not found** | Posts that don't exist in WordPress |
| **Other** | Posts skipped for other reasons (no navigation, etc.) |
| **Errors** | Posts that failed to update due to errors |

### Success Rate

```
Success Rate = (Successfully Updated / Total Posts Processed) × 100%
```

**Example:**
- 20,353 total posts
- 19,850 successfully updated
- Success rate = 97.5%

---

## Using the Reports

### Review Final Report

1. **Check success rate** - Should be > 95%
2. **Review errors** - Should be minimal
3. **Check not-found posts** - May need to investigate why posts weren't found
4. **Verify time** - Compare to estimates

### Investigate Not-Found Posts

1. Open not-found CSV file
2. Check if post IDs/slugs are correct
3. Verify posts exist in WordPress
4. May need to update CSV with correct IDs/slugs

### Debug Errors

1. Check console output/log file
2. Look for error messages
3. Common issues:
   - Authentication problems
   - Network timeouts
   - Invalid category names
   - Rate limiting

---

## Example Workflow

### After Script Completes

1. **Check final report:**
   ```bash
   cat final_report_*.txt
   ```

2. **Review statistics:**
   - Success rate should be high (>95%)
   - Errors should be minimal
   - Not-found posts should be reviewed

3. **Check not-found posts:**
   ```bash
   # If you used --not-found-report
   cat not_found_*.csv | head -20
   ```

4. **Verify in WordPress:**
   - Check a few updated posts manually
   - Verify categories were added correctly

5. **Archive reports:**
   ```bash
   mkdir -p reports/$(date +%Y%m%d)
   mv final_report_*.txt reports/$(date +%Y%m%d)/
   mv not_found_*.csv reports/$(date +%Y%m%d)/ 2>/dev/null
   ```

---

## Report File Naming

### Final Report

- **Format:** `final_report_YYYYMMDD_HHMMSS.txt`
- **Dry run:** `final_report_DRYRUN_YYYYMMDD_HHMMSS.txt`
- **Example:** `final_report_20250118_143022.txt`

### Not-Found Reports

- **Format:** `{base_name}_batch{batch_num}_file{file_num}.csv`
- **Example:** `not_found_batch1_file1.csv`
- **Only created if:** `--not-found-report` flag is used

---

## Tips

1. ✅ **Always review the final report** - Check success rate and errors
2. ✅ **Save reports** - Archive them for future reference
3. ✅ **Compare reports** - Track improvements over time
4. ✅ **Investigate not-found posts** - May indicate data issues
5. ✅ **Check timing** - Compare actual vs estimated time

---

## Troubleshooting

### No Final Report Generated

**Check:**
- Script completed successfully (not interrupted)
- Write permissions in directory
- Disk space available

**Solution:**
- Check console output for errors
- Manually review log file
- Re-run script if needed

### Not-Found Report Missing

**Check:**
- Used `--not-found-report` flag
- There were actually not-found posts
- File permissions

**Solution:**
- Re-run with `--not-found-report` flag
- Check if all posts were found (good news!)

### Report Shows Errors

**Check:**
- Authentication credentials
- WordPress site accessibility
- Network connection
- Category names (valid characters)

**Solution:**
- Review error messages in log
- Test connection: `test_wordpress_connection.py`
- Fix issues and re-run

---

**All reports are saved automatically - no additional action needed!**

