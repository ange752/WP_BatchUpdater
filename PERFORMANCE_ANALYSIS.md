# Performance Analysis: Local vs EC2

## Current Setup Analysis

### Your Data
- **Total CSV files:** 291
- **Total posts:** ~20,351
- **Files with navigation:** ~290

### Processing Requirements
- **API calls per post:** ~3-5 requests
  - 1 request to find post
  - 1-3 requests to get/create categories
  - 1 request to update post
- **Current delay:** 0.5 seconds between requests
- **Rate limiting:** WordPress.com may have limits

---

## Time Estimates

### Local Machine (Current Setup)

**With 0.5s delay (default):**
- **Per post:** ~1.5-2.5 seconds
- **Total time:** **8-14 hours** for all posts
- **Rate:** ~24-40 posts/minute

**With 0.3s delay (faster, riskier):**
- **Total time:** **5-8 hours**
- **Rate:** ~40-66 posts/minute

**With 1.0s delay (safer):**
- **Total time:** **14-24 hours**
- **Rate:** ~12-20 posts/minute

### EC2 Instance

**Advantages:**
- ✅ **Faster network** - Lower latency to WordPress.com
- ✅ **Can run 24/7** - Don't need your computer on
- ✅ **No interruptions** - Won't stop if you close laptop
- ✅ **Better for large batches** - Designed for long-running tasks

**Time savings:**
- **Network latency:** ~50-100ms faster per request
- **Total savings:** ~30-60 minutes (not huge, but consistent)
- **Main benefit:** Reliability and unattended operation

**Estimated time on EC2:**
- **With 0.5s delay:** **7-13 hours**
- **With 0.3s delay:** **4-7 hours**

---

## Cost-Benefit Analysis

### EC2 Costs
- **t3.micro:** ~$0.01/hour = **$0.10-0.15** for full run
- **t3.small:** ~$0.02/hour = **$0.20-0.30** for full run
- **Free tier:** First 750 hours/month free (if eligible)

### Local Machine
- **Cost:** $0 (electricity negligible)
- **Time:** 8-14 hours (your computer needs to stay on)
- **Risk:** Interruption if computer sleeps/closes

---

## Recommendation

### Use EC2 If:
- ✅ You want to run it overnight/unattended
- ✅ Your computer might sleep/close during processing
- ✅ You want guaranteed completion
- ✅ You have AWS account set up
- ✅ You want to run multiple batches

### Use Local Machine If:
- ✅ You can leave computer on for 8-14 hours
- ✅ You want to monitor progress
- ✅ You don't want to set up EC2
- ✅ Cost is a concern (though EC2 is very cheap)

---

## Optimization Strategies

### 1. Reduce Delay (Faster, Riskier)
```bash
# Use 0.3s instead of 0.5s
python batch_update_wordpress_posts.py ... --delay 0.3
```
**Savings:** ~2-4 hours
**Risk:** Higher chance of rate limiting

### 2. Process in Batches
```bash
# Process large files first
python batch_update_wordpress_posts.py ... --file "csv_from_excel/foodchannel_Food_News.csv"
python batch_update_wordpress_posts.py ... --file "csv_from_excel/foodchannel_Hot_amp_Cool.csv"
# etc.
```
**Benefit:** Can pause between batches, verify progress

### 3. Parallel Processing (Advanced)
- Run multiple instances on different file sets
- Requires careful coordination
- **Not recommended** - risk of conflicts

### 4. Skip Posts Without Navigation
- Only process posts that have navigation categories
- **Savings:** ~10-15% of posts
- Already handled by script (skips automatically)

---

## EC2 Setup Guide (If You Want To)

### Quick EC2 Setup

1. **Launch EC2 Instance:**
   - Type: t3.micro or t3.small
   - OS: Amazon Linux 2 or Ubuntu
   - Storage: 8GB (enough for files)

2. **Transfer Files:**
   ```bash
   # From your local machine
   scp -r csv_from_excel/ ec2-user@your-instance:/home/ec2-user/
   scp *.py ec2-user@your-instance:/home/ec2-user/
   scp requirements.txt ec2-user@your-instance:/home/ec2-user/
   ```

3. **Install Dependencies:**
   ```bash
   # On EC2
   sudo yum install python3 pip3  # Amazon Linux
   # or
   sudo apt install python3 pip3  # Ubuntu
   
   pip3 install -r requirements.txt
   ```

4. **Run with nohup (runs in background):**
   ```bash
   nohup python3 batch_update_wordpress_posts.py \
     --site "https://foodchannel0.wpcomstaging.com" \
     --username "angela_foodchannel" \
     --app-password "YOUR_PASSWORD" \
     --file "csv_from_excel/foodchannel_*.csv" \
     --not-found-report not_found.csv \
     > update_log.txt 2>&1 &
   ```

5. **Monitor Progress:**
   ```bash
   tail -f update_log.txt
   ```

---

## Realistic Time Estimates

### Conservative (Safe)
- **Delay:** 1.0 second
- **Time:** **14-24 hours**
- **Best for:** First run, when testing

### Balanced (Recommended)
- **Delay:** 0.5 second
- **Time:** **8-14 hours**
- **Best for:** Production runs

### Aggressive (Faster)
- **Delay:** 0.3 second
- **Time:** **5-8 hours**
- **Best for:** When you're confident, monitoring closely

---

## Monitoring Progress

The script shows progress every 10 posts:
```
Processing CSV file: foodchannel_Food_amp_Drink.csv
Found 269 rows
  Progress: 10/269
  Progress: 20/269
  ...
```

**Estimate remaining time:**
- Check how many posts processed
- Calculate: `(remaining_posts × delay × 3) / 3600` = hours remaining

---

## My Recommendation

**For your first run:**
1. ✅ **Start local** with `--dry-run` to verify everything
2. ✅ **Test with 1 file** (small one) to measure actual time
3. ✅ **Run full batch locally** if you can leave computer on overnight
4. ✅ **Use EC2** if you want unattended operation

**Time estimate for your data:**
- **~20,351 posts × 0.5s delay × 3 requests = ~8.5 hours**

**Best approach:**
- Start it in the evening
- Let it run overnight
- Check results in the morning
- Review not-found report

---

## Quick Time Calculator

```python
# Your numbers
total_posts = 20351
delay = 0.5  # seconds
requests_per_post = 3

total_seconds = total_posts * delay * requests_per_post
hours = total_seconds / 3600

print(f"Estimated time: {hours:.1f} hours")
```

**Result:** ~8.5 hours with 0.5s delay

