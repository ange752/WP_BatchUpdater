# Time Estimates for Batch WordPress Update

## Summary

**Total Files:** 291 CSV files  
**Total Posts:** ~20,353 posts  
**Estimated Time:** **5.7 - 7.3 hours**

---

## Detailed Breakdown

### Post Distribution

- **Total posts:** 20,353
- **Average per file:** 69.9 posts
- **Median per file:** 1 post
- **Min per file:** 1 post
- **Max per file:** 15,915 posts

*Note: Most files have very few posts (median = 1), but a few files have many posts, which affects the total time.*

### Time Per Post

- **API call time:** ~0.3 seconds
- **Delay between requests:** 0.5 seconds (rate limiting)
- **Processing overhead:** ~0.2 seconds
- **Total per post:** ~1.0 second

### Total Processing Time

| Scenario | Time | Notes |
|----------|------|-------|
| **Base estimate** | 5.7 hours | Ideal conditions |
| **Conservative estimate** | 7.3 hours | With 30% buffer for errors/retries |
| **In days** | 0.24 - 0.31 days | Less than half a day |

---

## Batch Processing Timeline

With **50 files per batch** (6 batches total):

| Batch | Files | Posts | Time | Cumulative Time |
|-------|-------|-------|------|-----------------|
| 1 | 1-50 | ~3,392 | ~0.9 hours | 0.9 hours |
| 2 | 51-100 | ~3,392 | ~0.9 hours | 1.9 hours |
| 3 | 101-150 | ~3,392 | ~0.9 hours | 2.8 hours |
| 4 | 151-200 | ~3,392 | ~0.9 hours | 3.8 hours |
| 5 | 201-250 | ~3,392 | ~0.9 hours | 4.7 hours |
| 6 | 251-291 | ~3,393 | ~0.9 hours | 5.7 hours |

**Total:** 6 batches, ~5.7 hours

---

## Factors That Affect Time

### ⚡ Speed Up

- **Reduce delay:** `--delay 0.3` (faster, but may hit rate limits)
- **Parallel processing:** Not recommended (WordPress rate limits)
- **Skip dry-run:** Direct execution saves time

### 🐌 Slow Down

- **Network latency:** Slower connection = longer API calls
- **WordPress server load:** Busy server = slower responses
- **Errors/retries:** Failed requests add time
- **Large files:** Files with 10,000+ posts take longer

### ⚠️ Rate Limiting

WordPress may throttle requests if you go too fast:
- **Current delay:** 0.5 seconds (safe)
- **Minimum recommended:** 0.3 seconds
- **Too fast:** May get 429 (Too Many Requests) errors

---

## Real-World Scenarios

### Scenario 1: Local Machine (Good Connection)

```
Time: 5.7 - 6.5 hours
Best for: Monitoring progress, quick fixes
```

### Scenario 2: EC2 Instance (Stable Connection)

```
Time: 5.7 - 7.0 hours
Best for: Unattended overnight run
```

### Scenario 3: Slow Connection or Busy Server

```
Time: 7.0 - 9.0 hours
Best for: Patient waiting, or run overnight
```

---

## Recommended Schedule

### Option A: Overnight Run (Recommended)

**Start:** Evening (e.g., 8 PM)  
**Complete:** Early morning (e.g., 2-3 AM)  
**Duration:** ~6-7 hours

**Command:**
```bash
nohup python3 batch_update_with_pauses.py \
  --site "https://foodchannel0.wpcomstaging.com" \
  --username "angela_foodchannel" \
  --app-password "YOUR_PASSWORD" \
  --file-pattern "csv_from_excel/foodchannel_*.csv" \
  --batch-size 50 \
  --auto-continue \
  > update_log.txt 2>&1 &
```

### Option B: Daytime Run (With Monitoring)

**Start:** Morning (e.g., 9 AM)  
**Complete:** Afternoon (e.g., 3-4 PM)  
**Duration:** ~6-7 hours

**Command:**
```bash
python3 batch_update_with_pauses.py \
  --site "https://foodchannel0.wpcomstaging.com" \
  --username "angela_foodchannel" \
  --app-password "YOUR_PASSWORD" \
  --file-pattern "csv_from_excel/foodchannel_*.csv" \
  --batch-size 50
```

### Option C: Weekend Run

**Start:** Saturday morning  
**Complete:** Saturday afternoon  
**Duration:** ~6-7 hours

---

## Monitoring Progress

### Check Progress (Every Hour)

```bash
# On EC2 or local
tail -50 update_log.txt | grep "CUMULATIVE TOTALS" -A 10
```

### Expected Progress

| Time Elapsed | Expected Progress |
|--------------|-------------------|
| 1 hour | ~17% complete (Batch 1 done) |
| 2 hours | ~33% complete (Batch 2 done) |
| 3 hours | ~50% complete (Batch 3 done) |
| 4 hours | ~67% complete (Batch 4 done) |
| 5 hours | ~83% complete (Batch 5 done) |
| 6 hours | ~100% complete (All batches done) |

---

## Cost Estimates (EC2)

### t3.micro Instance

- **Cost per hour:** ~$0.01
- **Total cost (6 hours):** ~$0.06
- **Free tier:** 750 hours/month (plenty of room)

### t3.small Instance (Faster, Optional)

- **Cost per hour:** ~$0.02
- **Total cost (6 hours):** ~$0.12
- **Benefit:** Slightly faster processing

---

## Quick Reference

| Metric | Value |
|--------|-------|
| **Total files** | 291 |
| **Total posts** | ~20,353 |
| **Batches** | 6 (50 files each) |
| **Time per batch** | ~0.9 hours |
| **Total time** | 5.7 - 7.3 hours |
| **Best time to run** | Overnight or weekend |
| **EC2 cost** | ~$0.06 - $0.12 |

---

## Tips for Faster Processing

1. ✅ **Use EC2** - Stable connection, can run unattended
2. ✅ **Use auto-continue** - No manual intervention needed
3. ✅ **Run overnight** - Don't need to monitor
4. ✅ **Check logs periodically** - Ensure no errors
5. ⚠️ **Don't reduce delay too much** - May hit rate limits

---

## What If It Takes Longer?

If processing takes longer than expected:

1. **Check for errors:** `grep "Error" update_log.txt`
2. **Check network:** Test WordPress connection
3. **Check rate limits:** Look for 429 errors
4. **Review large files:** Files with 10,000+ posts take longer
5. **Increase delay:** Try `--delay 0.7` if getting errors

---

**Bottom Line:** Plan for **6-7 hours** of processing time. Run overnight on EC2 for best results!

