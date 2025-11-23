# Script Comparison: batch_update_wordpress_posts.py vs batch_update_with_pauses.py

## Quick Answer

**`batch_update_wordpress_posts.py`** = Main script that does the actual work  
**`batch_update_with_pauses.py`** = Wrapper that calls the main script in batches with status reports

---

## Detailed Comparison

### `batch_update_wordpress_posts.py` (Main Script)

**What it does:**
- Directly processes CSV/Excel files
- Updates WordPress posts via REST API
- Handles authentication, category creation, post updates
- Shows progress as it processes each file

**Features:**
- ✅ Processes files directly (no wrapper overhead)
- ✅ Faster execution (~5.7 hours for 291 files)
- ✅ Single final statistics report
- ✅ Supports CSV and Excel files
- ✅ Handles glob patterns (`foodchannel_*.csv`)
- ✅ Error handling and logging
- ✅ Dry-run mode
- ✅ Not-found and error reports

**Command:**
```bash
python3 batch_update_wordpress_posts.py \
  --site "https://foodchannel0.wpcomstaging.com" \
  --username "angela_foodchannel" \
  --app-password "YOUR_PASSWORD" \
  --file "csv_from_excel/foodchannel_*.csv" \
  --not-found-report not_found.csv \
  --error-report errors.csv \
  --delay 0.5
```

**Output:**
- Progress updates as files are processed
- Final statistics at the end
- Error messages as they occur

**Best for:**
- ✅ Unattended runs (EC2)
- ✅ When you want fastest processing
- ✅ Simple, direct execution
- ✅ When you don't need batch-by-batch monitoring

---

### `batch_update_with_pauses.py` (Batch Wrapper)

**What it does:**
- Wraps `batch_update_wordpress_posts.py`
- Processes files in batches (default: 50 files per batch)
- Calls the main script once per file
- Shows status report after each batch
- Pauses between batches (or auto-continues)

**Features:**
- ✅ Processes files in configurable batches
- ✅ Status report after each batch
- ✅ Cumulative statistics tracking
- ✅ Pause between batches (or auto-continue)
- ✅ Better progress monitoring
- ✅ Can resume from specific batch
- ⚠️ Slightly slower (~5.86 hours due to overhead)

**Command:**
```bash
python3 batch_update_with_pauses.py \
  --site "https://foodchannel0.wpcomstaging.com" \
  --username "angela_foodchannel" \
  --app-password "YOUR_PASSWORD" \
  --file-pattern "csv_from_excel/foodchannel_*.csv" \
  --batch-size 50 \
  --auto-continue
```

**Output:**
- Batch-by-batch progress
- Status report after each batch
- Cumulative statistics
- Final summary

**Best for:**
- ✅ When you want to monitor progress closely
- ✅ When you want batch-by-batch status
- ✅ When you might need to pause/resume
- ✅ Interactive monitoring

---

## Side-by-Side Comparison

| Feature | `batch_update_wordpress_posts.py` | `batch_update_with_pauses.py` |
|---------|-----------------------------------|-------------------------------|
| **Type** | Main script | Wrapper script |
| **Processing** | Direct file processing | Calls main script per file |
| **Speed** | Faster (~5.7 hours) | Slower (~5.86 hours) |
| **Overhead** | Minimal | ~12 minutes (script startup) |
| **Progress** | Continuous | Batch-by-batch |
| **Status Reports** | Final only | After each batch |
| **Pauses** | None | Between batches |
| **Monitoring** | Basic | Detailed |
| **Resume** | No | Yes (can skip batches) |
| **Best For** | Unattended runs | Interactive monitoring |

---

## How They Work Together

```
batch_update_with_pauses.py
    │
    ├─> Calls batch_update_wordpress_posts.py (file 1)
    ├─> Calls batch_update_wordpress_posts.py (file 2)
    ├─> Calls batch_update_wordpress_posts.py (file 3)
    │   ...
    └─> Shows batch summary
```

**Example flow:**
1. `batch_update_with_pauses.py` starts
2. Groups files into batches (50 files each)
3. For each file in batch:
   - Calls `batch_update_wordpress_posts.py --file file1.csv`
   - Calls `batch_update_wordpress_posts.py --file file2.csv`
   - etc.
4. Aggregates statistics from all files
5. Shows batch summary
6. Pauses (or auto-continues)
7. Repeats for next batch

---

## Speed Comparison

### `batch_update_wordpress_posts.py` (Direct)

```
Time: 5.7 hours
Overhead: 3 seconds (one script startup)
Total: 5.7 hours
```

### `batch_update_with_pauses.py` (Batched)

```
Time: 5.7 hours (same processing)
Overhead: ~12 minutes (291 script calls × 2.5s each)
Total: 5.86 hours
```

**Difference:** ~12 minutes slower (3.4% slower)

---

## When to Use Which

### Use `batch_update_wordpress_posts.py` When:

✅ **You want fastest processing**
- Unattended EC2 runs
- Overnight processing
- Don't need batch-by-batch monitoring

✅ **Simple execution**
- Just run and forget
- Single command
- Less complexity

✅ **Production runs**
- Final updates
- Large batches
- Time-sensitive

### Use `batch_update_with_pauses.py` When:

✅ **You want detailed monitoring**
- See progress after each batch
- Track cumulative statistics
- Monitor closely

✅ **Interactive runs**
- Want to review between batches
- Might need to stop/resume
- Testing or validation

✅ **Better visibility**
- Need batch-by-batch reports
- Want to catch issues early
- Prefer granular control

---

## Command Examples

### Direct Processing (Faster)

```bash
# Local
python3 batch_update_wordpress_posts.py \
  --site "https://foodchannel0.wpcomstaging.com" \
  --username "angela_foodchannel" \
  --app-password "YOUR_PASSWORD" \
  --file "csv_from_excel/foodchannel_*.csv" \
  --not-found-report not_found.csv \
  --error-report errors.csv \
  --delay 0.5

# EC2 (unattended)
nohup python3 batch_update_wordpress_posts.py \
  --site "https://foodchannel0.wpcomstaging.com" \
  --username "angela_foodchannel" \
  --app-password "YOUR_PASSWORD" \
  --file "csv_from_excel/foodchannel_*.csv" \
  --not-found-report not_found.csv \
  --error-report errors.csv \
  --delay 0.5 \
  > update_log.txt 2>&1 &
```

### Batch Processing (More Control)

```bash
# Interactive (pauses between batches)
python3 batch_update_with_pauses.py \
  --site "https://foodchannel0.wpcomstaging.com" \
  --username "angela_foodchannel" \
  --app-password "YOUR_PASSWORD" \
  --file-pattern "csv_from_excel/foodchannel_*.csv" \
  --batch-size 50

# Auto-continue (unattended)
nohup python3 batch_update_with_pauses.py \
  --site "https://foodchannel0.wpcomstaging.com" \
  --username "angela_foodchannel" \
  --app-password "YOUR_PASSWORD" \
  --file-pattern "csv_from_excel/foodchannel_*.csv" \
  --batch-size 50 \
  --auto-continue \
  > update_log.txt 2>&1 &
```

---

## Output Comparison

### `batch_update_wordpress_posts.py` Output

```
Processing CSV file: foodchannel_Recipes.csv
Found 100 rows
  Progress: 10/100
  Adding categories for post 12345 (recipe-slug): ['Recipes', 'Cooking']
    ✓ Updated: 3 total categories (2 new)
  Progress: 20/100
  ...

============================================================
UPDATE STATISTICS
============================================================
Total posts processed: 20,353
Successfully updated: 19,850
Skipped: 503
Errors: 5
```

### `batch_update_with_pauses.py` Output

```
======================================================================
BATCH 1 of 6
======================================================================
Processing 50 files in this batch...

  [1/50] Processing: foodchannel_Recipes.csv
    ✓ File completed successfully
  [2/50] Processing: foodchannel_Food_amp_Drink.csv
    ✓ File completed successfully
  ...

======================================================================
BATCH 1 SUMMARY
======================================================================
Posts processed this batch: 3,392
Successfully updated: 3,300
Skipped: 92
Errors: 0

======================================================================
CUMULATIVE TOTALS (All batches so far)
======================================================================
Total posts processed: 3,392
Successfully updated: 3,300
...
```

---

## Summary

| Aspect | `batch_update_wordpress_posts.py` | `batch_update_with_pauses.py` |
|--------|-----------------------------------|-------------------------------|
| **Role** | Main worker | Batch coordinator |
| **Speed** | ⚡ Faster | 🐢 Slightly slower |
| **Monitoring** | Basic | Detailed |
| **Control** | Simple | Granular |
| **Best Use** | Production/unattended | Testing/monitoring |

**Recommendation:**
- **For EC2/unattended:** Use `batch_update_wordpress_posts.py` (faster, simpler)
- **For monitoring/testing:** Use `batch_update_with_pauses.py` (better visibility)

Both scripts produce the same end result - updated WordPress posts!

