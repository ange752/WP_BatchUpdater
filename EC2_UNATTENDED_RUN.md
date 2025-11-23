# Running Scripts Unattended on EC2

## Problem

When you SSH into EC2 and run a script, if you disconnect or close your terminal, the process gets killed. This is because the process receives a SIGHUP (hang up) signal when your SSH session ends.

## Solution: Use `nohup` (No Hang Up)

The `nohup` command prevents the process from being killed when you log out.

---

## Method 1: Using `nohup` (Recommended)

### Basic Command

```bash
nohup python3 batch_update_wordpress_posts.py \
  --site "https://foodchannel0.wpcomstaging.com" \
  --username "angela_foodchannel" \
  --app-password "YOUR_PASSWORD" \
  --file "csv_from_excel/foodchannel_*.csv" \
  --not-found-report not_found_posts.csv \
  --delay 0.5 \
  > update_log.txt 2>&1 &
```

### What Each Part Does

- `nohup` - Prevents process from being killed on logout
- `python3 batch_update_wordpress_posts.py` - Your script
- `> update_log.txt` - Redirects standard output to log file
- `2>&1` - Redirects errors to same log file
- `&` - Runs in background

### Step-by-Step

1. **SSH into EC2:**
   ```bash
   ssh -i ~/Downloads/wordpress-updater-key.pem ec2-user@YOUR_EC2_IP
   ```

2. **Navigate to working directory:**
   ```bash
   cd ~/wordpress-update
   ```

3. **Start the script with nohup:**
   ```bash
   nohup python3 batch_update_wordpress_posts.py \
     --site "https://foodchannel0.wpcomstaging.com" \
     --username "angela_foodchannel" \
     --app-password "3QVz 2HT4 SInk wtD6 zu3R PzfM" \
     --file "csv_from_excel/foodchannel_*.csv" \
     --not-found-report not_found_posts.csv \
     --delay 0.5 \
     > update_log.txt 2>&1 &
   ```

4. **You'll see output like:**
   ```
   [1] 12345
   ```
   (The number is the process ID)

5. **You can now safely log out:**
   ```bash
   exit
   ```

6. **The script will continue running!**

---

## Method 2: Using `screen` (Alternative)

`screen` creates a virtual terminal that persists after logout.

### Setup

1. **Install screen (if not already installed):**
   ```bash
   # Amazon Linux
   sudo yum install screen -y
   
   # Ubuntu
   sudo apt install screen -y
   ```

2. **Start a screen session:**
   ```bash
   screen -S wordpress-update
   ```

3. **Run your script normally:**
   ```bash
   cd ~/wordpress-update
   python3 batch_update_wordpress_posts.py \
     --site "https://foodchannel0.wpcomstaging.com" \
     --username "angela_foodchannel" \
     --app-password "YOUR_PASSWORD" \
     --file "csv_from_excel/foodchannel_*.csv" \
     --not-found-report not_found_posts.csv \
     --delay 0.5
   ```

4. **Detach from screen:**
   - Press: `Ctrl+A` then `D`
   - Or type: `screen -d`

5. **Log out safely:**
   ```bash
   exit
   ```

6. **Reconnect later:**
   ```bash
   ssh -i ~/Downloads/wordpress-updater-key.pem ec2-user@YOUR_EC2_IP
   screen -r wordpress-update
   ```

---

## Method 3: Using `tmux` (Alternative)

Similar to `screen`, but more modern.

### Setup

1. **Install tmux:**
   ```bash
   # Amazon Linux
   sudo yum install tmux -y
   
   # Ubuntu
   sudo apt install tmux -y
   ```

2. **Start a tmux session:**
   ```bash
   tmux new -s wordpress-update
   ```

3. **Run your script:**
   ```bash
   cd ~/wordpress-update
   python3 batch_update_wordpress_posts.py \
     --site "https://foodchannel0.wpcomstaging.com" \
     --username "angela_foodchannel" \
     --app-password "YOUR_PASSWORD" \
     --file "csv_from_excel/foodchannel_*.csv" \
     --not-found-report not_found_posts.csv \
     --delay 0.5
   ```

4. **Detach:**
   - Press: `Ctrl+B` then `D`

5. **Reconnect later:**
   ```bash
   tmux attach -t wordpress-update
   ```

---

## Monitoring Your Script

### Check if Still Running

```bash
# SSH back into EC2
ssh -i ~/Downloads/wordpress-updater-key.pem ec2-user@YOUR_EC2_IP

# Check if process is running
ps aux | grep batch_update

# Or check by process name
pgrep -f batch_update_wordpress_posts
```

### View Live Log

```bash
# Watch the log file in real-time
tail -f ~/wordpress-update/update_log.txt

# Or view last 50 lines
tail -50 ~/wordpress-update/update_log.txt
```

### Check Progress

```bash
# Count how many posts processed
grep "Successfully updated" ~/wordpress-update/update_log.txt | tail -1

# Check for errors
grep "Error" ~/wordpress-update/update_log.txt

# Check statistics
grep "STATISTICS" ~/wordpress-update/update_log.txt -A 10
```

---

## Complete Example: Full Unattended Run

### Step 1: Connect to EC2

```bash
ssh -i ~/Downloads/wordpress-updater-key.pem ec2-user@54.123.45.67
```

### Step 2: Navigate to Directory

```bash
cd ~/wordpress-update
```

### Step 3: Verify Files

```bash
ls -la csv_from_excel/ | head -5
ls *.py
```

### Step 4: Test Connection (Optional)

```bash
python3 test_wordpress_connection.py \
  --site "https://foodchannel0.wpcomstaging.com" \
  --username "angela_foodchannel" \
  --app-password "YOUR_PASSWORD"
```

### Step 5: Start Unattended Run

```bash
nohup python3 batch_update_wordpress_posts.py \
  --site "https://foodchannel0.wpcomstaging.com" \
  --username "angela_foodchannel" \
  --app-password "3QVz 2HT4 SInk wtD6 zu3R PzfM" \
  --file "csv_from_excel/foodchannel_*.csv" \
  --not-found-report not_found_posts.csv \
  --delay 0.5 \
  > update_log.txt 2>&1 &
```

### Step 6: Note the Process ID

You'll see something like:
```
[1] 12345
```

### Step 7: Verify It's Running

```bash
# Check process
ps aux | grep 12345

# Or check log is being written
tail -f update_log.txt
```

### Step 8: Log Out Safely

```bash
exit
```

**The script will continue running!**

---

## Reconnecting and Checking Status

### Check if Still Running

```bash
# SSH back in
ssh -i ~/Downloads/wordpress-updater-key.pem ec2-user@YOUR_EC2_IP

# Check process
ps aux | grep batch_update

# View recent log entries
tail -20 ~/wordpress-update/update_log.txt
```

### Check Progress

```bash
cd ~/wordpress-update

# See how many posts processed
grep "Progress:" update_log.txt | tail -5

# Check for completion
grep "UPDATE STATISTICS" update_log.txt

# Check for errors
grep -i "error" update_log.txt | tail -10
```

### View Final Report

```bash
# Check if final report exists
ls -lt final_report_*.txt

# View final report
cat final_report_*.txt
```

---

## Stopping the Script (If Needed)

### Find Process ID

```bash
ps aux | grep batch_update_wordpress_posts
```

### Kill the Process

```bash
# Replace 12345 with actual process ID
kill 12345

# Or force kill if needed
kill -9 12345
```

---

## Troubleshooting

### Script Stopped After Logout

**Problem:** Script was killed when you logged out.

**Solution:** Make sure you used `nohup`:
```bash
nohup python3 script.py > log.txt 2>&1 &
```

**Check:** The `&` at the end is important!

### Can't See Output

**Problem:** Can't see what the script is doing.

**Solution:** Check the log file:
```bash
tail -f update_log.txt
```

### Process Not Found

**Problem:** `ps aux | grep batch_update` shows nothing.

**Possible reasons:**
1. Script completed successfully
2. Script crashed/errored out
3. Process was killed

**Check:**
```bash
# Check log for completion
tail -50 update_log.txt

# Check for errors
grep -i "error" update_log.txt

# Check if final report exists
ls final_report_*.txt
```

---

## Best Practices

### ✅ Do This

1. **Always use `nohup`** for unattended runs
2. **Redirect output** to a log file
3. **Test connection first** before long runs
4. **Check logs periodically** to ensure it's running
5. **Save process ID** for easy reference

### ❌ Don't Do This

1. **Don't run without `nohup`** - process will die on logout
2. **Don't forget the `&`** - script won't run in background
3. **Don't close terminal immediately** - wait a few seconds to verify it started
4. **Don't run multiple instances** - can cause conflicts

---

## Quick Reference

### Start Unattended Run

```bash
nohup python3 batch_update_wordpress_posts.py \
  --site "YOUR_SITE" \
  --username "YOUR_USERNAME" \
  --app-password "YOUR_PASSWORD" \
  --file "csv_from_excel/foodchannel_*.csv" \
  --not-found-report not_found.csv \
  > update_log.txt 2>&1 &
```

### Check Status

```bash
ps aux | grep batch_update
tail -f update_log.txt
```

### Stop Script

```bash
kill $(pgrep -f batch_update_wordpress_posts)
```

---

## Summary

**Recommended Method:** Use `nohup` with output redirection

**Command:**
```bash
nohup python3 batch_update_wordpress_posts.py [options] > log.txt 2>&1 &
```

**Benefits:**
- ✅ Simple and reliable
- ✅ No additional software needed
- ✅ Works on all Linux systems
- ✅ Easy to monitor via log file
- ✅ Survives SSH disconnection

**The script will run for ~5.7 hours unattended!**

