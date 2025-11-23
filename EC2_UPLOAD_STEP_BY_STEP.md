# Step-by-Step: Upload Files to EC2 and Run WordPress Update

## Prerequisites Checklist

Before starting, make sure you have:
- [ ] AWS account (free tier eligible)
- [ ] Access to AWS Console
- [ ] Your CSV files ready in `csv_from_excel/` directory
- [ ] WordPress Application Password ready
- [ ] About 30-45 minutes for setup

---

## Part 1: Launch EC2 Instance

### Step 1: Log into AWS Console

1. Go to **https://aws.amazon.com/console/**
2. Click **"Sign In to the Console"**
3. Enter your AWS credentials
4. Once logged in, search for **"EC2"** in the services search bar
5. Click on **EC2** service

### Step 2: Launch New Instance

1. In the EC2 dashboard, click the orange **"Launch Instance"** button (top right)
2. You'll see the "Launch an instance" page

### Step 3: Name Your Instance

1. In the **"Name and tags"** section, enter:
   - **Name:** `wordpress-batch-updater`
   - (Optional, but helpful for identification)

### Step 4: Choose Application and OS Images (AMI)

1. Scroll to **"Application and OS Images (AMI)"**
2. Select **"Amazon Linux"** (recommended) or **"Ubuntu"**
   - **Amazon Linux 2023** - Free tier eligible, easy to use
   - **Ubuntu 22.04 LTS** - Also good, widely used
3. Leave default selection (usually already selected)

### Step 5: Choose Instance Type

1. Scroll to **"Instance type"**
2. Click **"t3.micro"** (should be selected by default)
   - **Free tier eligible** (750 hours/month free)
   - **Cost:** ~$0.01/hour (~$0.09 for 8.5 hours)
   - **Specs:** 1 vCPU, 1 GB RAM (enough for this task)
3. If you want more power, select **t3.small** (~$0.02/hour)

### Step 6: Create Key Pair

1. Scroll to **"Key pair (login)"**
2. Click **"Create new key pair"**
3. **Key pair name:** `wordpress-updater-key`
4. **Key pair type:** RSA
5. **Private key file format:** `.pem` (for Mac/Linux) or `.ppk` (for Windows PuTTY)
6. Click **"Create key pair"**
7. **⚠️ IMPORTANT:** The .pem file will download automatically - **SAVE IT SECURELY!**
   - You won't be able to download it again
   - Store it in a safe location (e.g., `~/Downloads/wordpress-updater-key.pem`)

### Step 7: Network Settings

1. Scroll to **"Network settings"**
2. **Allow SSH traffic from:** 
   - Select **"My IP"** (recommended for security)
   - Or select **"Anywhere (0.0.0.0/0)"** if your IP changes (less secure)
3. **Allow HTTPS traffic from the internet:** ✅ **Yes** (needed for WordPress API)
4. Leave other settings as default

### Step 8: Configure Storage

1. Scroll to **"Configure storage"**
2. **Size (GiB):** `8` (default is fine, enough for files)
3. **Volume type:** `gp3` (default)
4. Leave other settings as default

### Step 9: Launch Instance

1. Scroll to bottom right
2. Click **"Launch instance"** (orange button)
3. Wait for **"Success"** message
4. Click **"View all instances"** (or go to EC2 → Instances)

### Step 10: Get Instance Details

1. In the **Instances** list, find your `wordpress-batch-updater` instance
2. Wait for **"Instance state"** to show **"Running"** (green checkmark)
3. Note the **"Public IPv4 address"** (e.g., `54.123.45.67`)
   - **Copy this IP address** - you'll need it!

---

## Part 2: Connect to EC2 Instance

### Step 11: Set Key File Permissions (Mac/Linux)

**On your local machine** (in Terminal):

```bash
# Navigate to where you saved the key file
cd ~/Downloads

# Set correct permissions (required for SSH)
chmod 400 wordpress-updater-key.pem

# Verify permissions
ls -l wordpress-updater-key.pem
# Should show: -r-------- (read-only for owner)
```

**On Windows:**
- Use PowerShell or PuTTY (different process)
- See AWS documentation for Windows SSH setup

### Step 12: Test SSH Connection

**On your local machine:**

```bash
# For Amazon Linux
ssh -i ~/Downloads/wordpress-updater-key.pem ec2-user@YOUR_INSTANCE_IP

# For Ubuntu (if you chose Ubuntu)
ssh -i ~/Downloads/wordpress-updater-key.pem ubuntu@YOUR_INSTANCE_IP
```

**Replace:**
- `~/Downloads/wordpress-updater-key.pem` with your actual key file path
- `YOUR_INSTANCE_IP` with the IP from Step 10 (e.g., `54.123.45.67`)

**Example:**
```bash
ssh -i ~/Downloads/wordpress-updater-key.pem ec2-user@54.123.45.67
```

**First time connection:**
- You'll see: `Are you sure you want to continue connecting (yes/no)?`
- Type: `yes` and press Enter
- You should now be connected to EC2! (You'll see a prompt like `[ec2-user@ip-xxx-xxx-xxx-xxx ~]$`)

---

## Part 3: Install Software on EC2

### Step 13: Update System

**On EC2** (you should be connected via SSH):

```bash
# For Amazon Linux
sudo yum update -y

# For Ubuntu (if using Ubuntu)
sudo apt update && sudo apt upgrade -y
```

**Wait for update to complete** (may take 2-3 minutes)

### Step 14: Install Python 3

**On EC2:**

```bash
# For Amazon Linux
sudo yum install python3 python3-pip -y

# For Ubuntu
sudo apt install python3 python3-pip -y
```

**Verify installation:**
```bash
python3 --version
# Should show: Python 3.x.x
```

### Step 15: Install Python Packages

**On EC2:**

```bash
pip3 install requests openpyxl --user
```

**Verify installation:**
```bash
python3 -c "import requests, openpyxl; print('✓ Packages installed successfully')"
```

**Should show:** `✓ Packages installed successfully`

### Step 16: Create Working Directory

**On EC2:**

```bash
mkdir -p ~/wordpress-update
cd ~/wordpress-update
pwd
# Should show: /home/ec2-user/wordpress-update (or /home/ubuntu/wordpress-update)
```

---

## Part 4: Transfer Files from Local to EC2

### Step 17: Open New Terminal (Keep EC2 Connected)

**On your local machine:**
- Open a **NEW terminal window** (keep the EC2 SSH connection open)
- This new terminal is for file transfers

### Step 18: Navigate to Project Directory

**In the new local terminal:**

```bash
cd /Users/angela/WordpressStuff
ls -la csv_from_excel/ | head -5
# Verify CSV files are there
```

### Step 19: Transfer CSV Files

**In the new local terminal:**

```bash
# Replace with your actual values:
# - Path to your key file
# - Your EC2 instance IP
# - Username (ec2-user for Amazon Linux, ubuntu for Ubuntu)

scp -i ~/Downloads/wordpress-updater-key.pem \
  -r csv_from_excel/ \
  ec2-user@54.123.45.67:~/wordpress-update/
```

**What this does:**
- `scp` - Secure copy command
- `-i` - Identity file (your key)
- `-r` - Recursive (copy entire directory)
- `csv_from_excel/` - Source directory (local)
- `ec2-user@IP:~/wordpress-update/` - Destination (EC2)

**Example with your values:**
```bash
scp -i ~/Downloads/wordpress-updater-key.pem \
  -r csv_from_excel/ \
  ec2-user@YOUR_ACTUAL_IP:~/wordpress-update/
```

**Wait for transfer** - This may take 2-5 minutes depending on file size and connection speed.

### Step 20: Transfer Python Scripts

**In the same local terminal:**

```bash
scp -i ~/Downloads/wordpress-updater-key.pem \
  batch_update_wordpress_posts.py \
  batch_update_with_pauses.py \
  test_wordpress_connection.py \
  ec2-user@YOUR_ACTUAL_IP:~/wordpress-update/
```

### Step 21: Transfer Requirements File (Optional)

```bash
scp -i ~/Downloads/wordpress-updater-key.pem \
  requirements.txt \
  ec2-user@YOUR_ACTUAL_IP:~/wordpress-update/
```

### Step 22: Verify Files on EC2

**Back in your EC2 SSH terminal:**

```bash
cd ~/wordpress-update
ls -la

# Check CSV files
ls csv_from_excel/ | wc -l
# Should show: 291 (or close to it)

# Check scripts
ls *.py
# Should show: batch_update_wordpress_posts.py, test_wordpress_connection.py
```

---

## Part 5: Test Connection

### Step 23: Test WordPress Connection

**On EC2:**

```bash
cd ~/wordpress-update

python3 test_wordpress_connection.py \
  --site "https://foodchannel0.wpcomstaging.com" \
  --username "angela_foodchannel" \
  --app-password "3QVz 2HT4 SInk wtD6 zu3R PzfM"
```

**Expected output:**
```
✓ REST API is available
✓ Authentication successful
✓ Logged in as: angela smith
✓ Can read posts
✓ Can access categories
✓ All tests passed! Ready to update posts.
```

**If you see errors:**
- Check Application Password is correct
- Verify site URL is correct
- Check internet connection on EC2

---

## Part 6: Run Update

### Step 24: Test with Dry Run (Recommended First)

**On EC2:**

```bash
cd ~/wordpress-update

python3 batch_update_wordpress_posts.py \
  --site "https://foodchannel0.wpcomstaging.com" \
  --username "angela_foodchannel" \
  --app-password "3QVz 2HT4 SInk wtD6 zu3R PzfM" \
  --file "csv_from_excel/foodchannel_Recipes.csv" \
  --dry-run
```

**Review the output** - Should show what would be updated without actually updating.

### Step 25: Run Full Update in Background

**Option A: Using batch processing with pauses (Recommended)**

**On EC2:**

```bash
cd ~/wordpress-update

nohup python3 batch_update_with_pauses.py \
  --site "https://foodchannel0.wpcomstaging.com" \
  --username "angela_foodchannel" \
  --app-password "3QVz 2HT4 SInk wtD6 zu3R PzfM" \
  --file-pattern "csv_from_excel/foodchannel_*.csv" \
  --batch-size 50 \
  --auto-continue \
  --not-found-report "not_found" \
  --delay 0.5 \
  > update_log.txt 2>&1 &
```

**Benefits:**
- Processes files in batches of 50
- Shows status reports after each batch
- Better progress tracking
- Easier to monitor

**Option B: Direct processing (all files at once)**

**On EC2:**

```bash
cd ~/wordpress-update

nohup python3 batch_update_wordpress_posts.py \
  --site "https://foodchannel0.wpcomstaging.com" \
  --username "angela_foodchannel" \
  --app-password "3QVz 2HT4 SInk wtD6 zu3R PzfM" \
  --file "csv_from_excel/foodchannel_*.csv" \
  --not-found-report not_found_posts.csv \
  --delay 0.5 \
  > update_log.txt 2>&1 &
```

**What this does:**
- `nohup` - Keeps running even if you disconnect
- `> update_log.txt` - Saves all output to log file
- `2>&1` - Includes errors in log
- `&` - Runs in background

**After running, you'll see:**
```
[1] 12345
```
(The number is the process ID)

**You can now safely disconnect** - the script will keep running!

### Step 26: Monitor Progress (Optional)

**If you want to watch progress:**

```bash
# Watch live log
tail -f update_log.txt

# Press Ctrl+C to stop watching (script keeps running)
```

**Check if still running:**
```bash
ps aux | grep batch_update
# Should show the python process
```

**Check progress:**
```bash
# See how many posts processed
grep "Progress:" update_log.txt | tail -5

# See recent activity
tail -20 update_log.txt
```

---

## Part 7: Retrieve Results

### Step 27: Wait for Completion

**Estimated time:** ~8.5 hours

**Check if done:**
```bash
# On EC2
tail update_log.txt | grep "UPDATE STATISTICS"
# When you see this, it's done!
```

### Step 28: Download Results

**On your local machine** (new terminal):

```bash
# Download log file
scp -i ~/Downloads/wordpress-updater-key.pem \
  ec2-user@YOUR_ACTUAL_IP:~/wordpress-update/update_log.txt \
  ./

# Download not-found report
scp -i ~/Downloads/wordpress-updater-key.pem \
  ec2-user@YOUR_ACTUAL_IP:~/wordpress-update/not_found_posts.csv \
  ./
```

### Step 29: Review Results

**On your local machine:**

```bash
# View final statistics
tail -50 update_log.txt | grep -A 20 "UPDATE STATISTICS"

# View not-found posts
head -20 not_found_posts.csv
```

---

## Part 8: Cleanup

### Step 30: Stop EC2 Instance (Save Money)

**In AWS Console:**
1. Go to EC2 → Instances
2. Select your instance
3. Click **"Instance state"** → **"Stop instance"**
4. Confirm

**Cost saved:** ~$0.01/hour while stopped

**To restart later:**
- Click **"Instance state"** → **"Start instance"**
- Note: IP address may change (use new IP for SSH)

### Step 31: Terminate Instance (If Completely Done)

**⚠️ Only if you're finished and don't need it anymore:**

1. Select instance
2. Click **"Instance state"** → **"Terminate instance"**
3. Confirm

**⚠️ Warning:** This permanently deletes the instance and all data!

---

## Quick Command Reference

### Connect to EC2
```bash
ssh -i ~/Downloads/wordpress-updater-key.pem ec2-user@YOUR_IP
```

### Transfer Files
```bash
scp -i ~/Downloads/wordpress-updater-key.pem -r csv_from_excel/ \
  ec2-user@YOUR_IP:~/wordpress-update/
```

### Run Update (Batch Processing - Recommended)
```bash
nohup python3 batch_update_with_pauses.py \
  --site "https://foodchannel0.wpcomstaging.com" \
  --username "angela_foodchannel" \
  --app-password "YOUR_PASSWORD" \
  --file-pattern "csv_from_excel/foodchannel_*.csv" \
  --batch-size 50 \
  --auto-continue \
  --not-found-report "not_found" \
  > update_log.txt 2>&1 &
```

### Run Update (Direct Processing)
```bash
nohup python3 batch_update_wordpress_posts.py \
  --site "https://foodchannel0.wpcomstaging.com" \
  --username "angela_foodchannel" \
  --app-password "YOUR_PASSWORD" \
  --file "csv_from_excel/foodchannel_*.csv" \
  --not-found-report not_found.csv \
  > update_log.txt 2>&1 &
```

### Monitor
```bash
# Watch live log
tail -f update_log.txt

# Check current batch (if using batch processing)
grep "BATCH" update_log.txt | tail -1

# Check statistics
grep "CUMULATIVE TOTALS" update_log.txt -A 10 | tail -15
```

### Download Results
```bash
scp -i ~/Downloads/wordpress-updater-key.pem \
  ec2-user@YOUR_IP:~/wordpress-update/update_log.txt ./
```

---

## Troubleshooting

### Can't Connect via SSH

**Check:**
- ✅ Key file permissions: `chmod 400 wordpress-updater-key.pem`
- ✅ Security group allows SSH from your IP
- ✅ Instance is "Running" (not "Stopped")
- ✅ Using correct username (`ec2-user` or `ubuntu`)

### Files Not Transferring

**Check:**
- ✅ Key file path is correct
- ✅ Instance IP is correct
- ✅ Files exist locally
- ✅ Enough disk space: `df -h` (on EC2)

### Script Stops

**Check:**
- ✅ Used `nohup` command
- ✅ Check for errors: `tail update_log.txt`
- ✅ Check if process died: `ps aux | grep python3`

---

## Time Estimates

- **EC2 Setup:** 10-15 minutes
- **File Transfer:** 2-5 minutes
- **Testing:** 5 minutes
- **Full Update:** ~8.5 hours (unattended)
- **Total Setup Time:** ~20-25 minutes

---

## Cost Summary

- **t3.micro:** ~$0.09 for 8.5 hours
- **Free tier:** First 750 hours/month free (if eligible)
- **Total cost:** ~$0.09 (or free if eligible)

---

## Success Checklist

- [ ] EC2 instance launched and running
- [ ] Connected via SSH
- [ ] Python 3 installed
- [ ] Packages installed
- [ ] Files transferred
- [ ] Connection test passed
- [ ] Dry-run test passed
- [ ] Full update running in background
- [ ] Monitoring set up
- [ ] Results downloaded

---

You're all set! The script will run unattended for ~8.5 hours and update all your WordPress posts.

