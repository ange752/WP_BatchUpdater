# Batch Processing with Pauses Guide

## Overview

The `batch_update_with_pauses.py` script processes CSV files in batches, automatically pausing after each batch to show a status report. This allows you to:

- Monitor progress in manageable chunks
- Review statistics before continuing
- Stop and resume if needed
- Process large numbers of files safely

## Features

- ✅ Processes files in configurable batches (default: 50 files)
- ✅ Shows detailed status report after each batch
- ✅ Cumulative statistics across all batches
- ✅ Pauses for confirmation before continuing (or auto-continue mode)
- ✅ Handles errors gracefully
- ✅ Supports dry-run mode for testing

## Quick Start

### Basic Usage (Interactive Mode)

```bash
python batch_update_with_pauses.py \
  --site "https://foodchannel0.wpcomstaging.com" \
  --username "angela_foodchannel" \
  --app-password "YOUR_PASSWORD" \
  --file-pattern "csv_from_excel/foodchannel_*.csv" \
  --batch-size 50
```

**What happens:**
1. Script finds all matching CSV files (291 files)
2. Groups them into batches of 50 (6 batches total)
3. Processes first batch (50 files)
4. Shows status report
5. **Pauses** - waits for you to press Enter
6. Continues to next batch
7. Repeats until all batches complete

### Auto-Continue Mode (Unattended)

For unattended runs (like on EC2), use `--auto-continue`:

```bash
python batch_update_with_pauses.py \
  --site "https://foodchannel0.wpcomstaging.com" \
  --username "angela_foodchannel" \
  --app-password "YOUR_PASSWORD" \
  --file-pattern "csv_from_excel/foodchannel_*.csv" \
  --batch-size 50 \
  --auto-continue
```

**What happens:**
- Processes batches automatically
- Shows status report after each batch
- Waits 5 seconds between batches (instead of prompting)
- Continues until all batches complete

### Dry Run (Test First)

Always test with `--dry-run` first:

```bash
python batch_update_with_pauses.py \
  --site "https://foodchannel0.wpcomstaging.com" \
  --username "angela_foodchannel" \
  --app-password "YOUR_PASSWORD" \
  --file-pattern "csv_from_excel/foodchannel_*.csv" \
  --batch-size 10 \
  --dry-run
```

**Note:** Using smaller batch size (10) for testing is recommended.

## Command Options

| Option | Required | Default | Description |
|--------|----------|---------|-------------|
| `--site` | ✅ Yes | - | WordPress site URL |
| `--username` | ✅ Yes | - | WordPress username |
| `--app-password` | ✅ Yes | - | WordPress Application Password |
| `--file-pattern` | ✅ Yes | - | CSV file pattern (e.g., `"csv_from_excel/foodchannel_*.csv"`) |
| `--batch-size` | No | 50 | Number of files per batch |
| `--delay` | No | 0.5 | Delay between requests (seconds) |
| `--dry-run` | No | - | Test mode (no actual updates) |
| `--replace` | No | - | Replace categories (instead of adding) |
| `--not-found-report` | No | - | Base name for not-found reports |
| `--auto-continue` | No | - | Auto-continue without prompting |

## Example Output

```
======================================================================
BATCH PROCESSING SETUP
======================================================================
Total CSV files found: 291
Batch size: 50 files per batch
Total batches: 6
Mode: LIVE UPDATE
Auto-continue: No (will pause after each batch)
======================================================================

Press Enter to start, or Ctrl+C to cancel... 

📦 Batch 1/6
   Files 1-50 of 291
   Files in this batch: 50

======================================================================
BATCH 1 of 6
======================================================================
Processing 50 files in this batch...

  [1/50] Processing: foodchannel_Appetizers.csv
    ✓ File completed successfully
  [2/50] Processing: foodchannel_Beverages.csv
    ✓ File completed successfully
  ...
  [50/50] Processing: foodchannel_Recipes.csv
    ✓ File completed successfully

  Batch 1 summary: 50 successful, 0 errors

======================================================================
BATCH 1 SUMMARY
======================================================================
Posts processed this batch: 1,234
Successfully updated: 1,200
Skipped: 34
  - Not found: 12
Errors: 0

======================================================================
CUMULATIVE TOTALS (All batches so far)
======================================================================
Total posts processed: 1,234
Successfully updated: 1,200
Skipped: 34
  - Not found: 12
Errors: 0

Success rate: 97.2%
======================================================================

⏸️  Paused after batch 1
   Ready to process batch 2 of 6

Press Enter to continue to next batch, or 'q' to quit: 
```

## Batch Size Recommendations

| Scenario | Batch Size | Reason |
|----------|------------|--------|
| **Testing** | 10 | Quick feedback, easy to review |
| **Local run** | 25-50 | Good balance of progress and monitoring |
| **EC2 unattended** | 50-100 | Larger batches, auto-continue mode |
| **Slow connection** | 20-30 | Smaller batches, more frequent checks |

## Status Reports

After each batch, you'll see:

### Batch Summary
- Posts processed in this batch
- Successfully updated
- Skipped (with breakdown)
- Errors

### Cumulative Totals
- Total posts processed across all batches
- Overall success rate
- Running totals for all metrics

## Error Handling

- **Individual file errors:** Script continues to next file
- **Batch errors:** Shown in summary, doesn't stop processing
- **Timeout:** 30 minutes per file (configurable)
- **Connection errors:** Logged, script continues

## Not-Found Reports

If you specify `--not-found-report`, separate reports are created for each batch:

```bash
--not-found-report "not_found"
```

Creates:
- `not_found_batch1_file1.csv`
- `not_found_batch1_file2.csv`
- `not_found_batch2_file1.csv`
- etc.

## Stopping and Resuming

### Stop During Processing

Press `Ctrl+C` to stop:
- Current file will complete
- Batch summary will be shown
- Script exits cleanly

### Resume Later

The script doesn't track which files were processed. To resume:

1. Move processed files to a `processed/` folder
2. Run script again on remaining files
3. Or manually skip already-processed files

**Future enhancement:** Could add `--skip-processed` flag with a log file.

## Time Estimates

For 291 files with 50 files per batch:

| Batch | Files | Estimated Time |
|-------|-------|----------------|
| Batch 1 | 1-50 | ~1.4 hours |
| Batch 2 | 51-100 | ~1.4 hours |
| Batch 3 | 101-150 | ~1.4 hours |
| Batch 4 | 151-200 | ~1.4 hours |
| Batch 5 | 201-250 | ~1.4 hours |
| Batch 6 | 251-291 | ~1.1 hours |
| **Total** | **291** | **~8.5 hours** |

*Based on ~100 posts per file, 0.5s delay between requests*

## Usage on EC2

### Recommended EC2 Command

```bash
cd ~/wordpress-update

nohup python3 batch_update_with_pauses.py \
  --site "https://foodchannel0.wpcomstaging.com" \
  --username "angela_foodchannel" \
  --app-password "YOUR_PASSWORD" \
  --file-pattern "csv_from_excel/foodchannel_*.csv" \
  --batch-size 50 \
  --auto-continue \
  --not-found-report "not_found" \
  --delay 0.5 \
  > batch_update_log.txt 2>&1 &
```

### Monitor Progress

```bash
# Watch live log
tail -f batch_update_log.txt

# Check current batch
grep "BATCH" batch_update_log.txt | tail -1

# Check statistics
grep "CUMULATIVE TOTALS" batch_update_log.txt -A 10 | tail -15
```

## Troubleshooting

### Script Hangs

**Check:**
- Network connection
- WordPress site is accessible
- Application Password is correct

**Solution:**
- Press `Ctrl+C` to stop
- Check last processed file
- Resume from that point

### Too Many Errors

**Check:**
- WordPress site URL is correct
- Authentication credentials are valid
- CSV files have correct format

**Solution:**
- Run with `--dry-run` first
- Test with single file
- Check error messages in output

### Batch Size Too Large

**Symptoms:**
- Script times out
- Memory issues
- Connection errors

**Solution:**
- Reduce `--batch-size` (try 25 or 20)
- Increase `--delay` (try 1.0 second)
- Process fewer files at once

## Best Practices

1. ✅ **Always test first** with `--dry-run` and small batch size
2. ✅ **Start with small batches** (10-20 files) to verify everything works
3. ✅ **Use auto-continue on EC2** for unattended runs
4. ✅ **Monitor first batch** to ensure everything is working correctly
5. ✅ **Save not-found reports** to review posts that weren't found
6. ✅ **Check cumulative stats** to track overall progress

## Comparison: Batch Script vs Direct Script

| Feature | `batch_update_with_pauses.py` | `batch_update_wordpress_posts.py` |
|---------|------------------------------|-----------------------------------|
| **Pauses** | ✅ Yes (after each batch) | ❌ No |
| **Status reports** | ✅ Detailed per batch | ✅ Final only |
| **Progress tracking** | ✅ Cumulative stats | ❌ Per-file only |
| **Error recovery** | ✅ Continues on errors | ✅ Continues on errors |
| **Unattended** | ✅ Auto-continue mode | ✅ Yes (nohup) |
| **Best for** | Monitoring, control | Simple, fast runs |

## Next Steps

1. Test with `--dry-run` and small batch size
2. Run first batch interactively to verify
3. Use `--auto-continue` for full run
4. Monitor progress periodically
5. Review final statistics and not-found reports

---

**Ready to start?** Run with `--dry-run` first!

