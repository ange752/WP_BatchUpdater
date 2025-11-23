# EC2 Setup Guide for WordPress Batch Update

## Overview

This guide walks you through setting up an EC2 instance to run the WordPress batch update script unattended.

**Benefits:**
- ✅ Runs 24/7 without your computer
- ✅ Won't stop if your computer sleeps
- ✅ Slightly faster (~30-60 min savings)
- ✅ Cost: ~$0.10-0.15 for full run

---

## Part 1: Launch EC2 Instance

### Step 1: Log into AWS Console

1. Go to https://aws.amazon.com/console/
2. Sign in to your AWS account
3. Navigate to **EC2** service

### Step 2: Launch Instance

1. Click **"Launch Instance"**
2. **Name:** `wordpress-batch-updater` (optional)

### Step 3: Choose AMI (Operating System)

**Recommended:**
- **Amazon Linux 2023** (free tier eligible)
- **Ubuntu 22.04 LTS** (also good)

### Step 4: Choose Instance Type

**Recommended:**
- **t3.micro** - 1 vCPU, 1 GB RAM (~$0.01/hour)
- **t3.small** - 2 vCPU, 2 GB RAM (~$0.02/hour) - if you have budget

**Free Tier:** t3.micro is free for first 750 hours/month (if eligible)

### Step 5: Create/Select Key Pair

1. **Key pair name:** `wordpress-updater-key` (or choose existing)
2. **Key pair type:** RSA
3. **Private key file format:** `.pem`
4. **Click "Create key pair"**
5. **Download the .pem file** - save it securely!

### Step 6: Network Settings

- **Allow SSH traffic:** ✅ Yes (from your IP)
- **Allow HTTPS traffic:** ✅ Yes (for WordPress API)

### Step 7: Configure Storage

- **Size:** 8 GB (enough for files and scripts)
- **Volume type:** gp3 (default)

### Step 8: Launch Instance

1. Click **"Launch instance"**
2. Wait for instance to be **"Running"** (green checkmark)
3. Note the **Public IPv4 address** (you'll need this)

---

## Part 2: Connect to EC2 Instance

### Step 9: Set Permissions on Key File

**On Mac/Linux:**
```bash
chmod 400 wordpress-updater-key.pem
```

**On Windows (PowerShell):**
```powershell
icacls wordpress-updater-key.pem /inheritance:r
icacls wordpress-updater-key.pem /grant:r "%username%:R"
```

### Step 10: Connect via SSH

**For Amazon Linux:**
```bash
ssh -i wordpress-updater-key.pem ec2-user@YOUR_INSTANCE_IP
```

**For Ubuntu:**
```bash
ssh -i wordpress-updater-key.pem ubuntu@YOUR_INSTANCE_IP
```

**Replace:**
- `wordpress-updater-key.pem` with your key file path
- `YOUR_INSTANCE_IP` with your instance's public IP

**Example:**
```bash
ssh -i ~/Downloads/wordpress-updater-key.pem ec2-user@54.123.45.67
```

---

## Part 3: Install Dependencies

### Step 11: Update System (Amazon Linux)

```bash
sudo yum update -y
```

### Step 11: Update System (Ubuntu)

```bash
sudo apt update
sudo apt upgrade -y
```

### Step 12: Install Python 3

**Amazon Linux:**
```bash
sudo yum install python3 python3-pip -y
python3 --version
```

**Ubuntu:**
```bash
sudo apt install python3 python3-pip -y
python3 --version
```

### Step 13: Install Python Packages

```bash
pip3 install requests openpyxl --user
```

**Verify:**
```bash
python3 -c "import requests, openpyxl; print('✓ Packages installed')"
```

---

## Part 4: Transfer Files to EC2

### Step 14: Create Directory on EC2

```bash
mkdir -p ~/wordpress-update
cd ~/wordpress-update
```

### Step 15: Transfer Files from Local Machine

**From your local machine** (in a new terminal, NOT on EC2):

```bash
# Navigate to your project directory
cd /Users/angela/WordpressStuff

# Transfer CSV files
scp -i ~/path/to/wordpress-updater-key.pem \
  -r csv_from_excel/ \
  ec2-user@YOUR_INSTANCE_IP:~/wordpress-update/

# Transfer Python scripts
scp -i ~/path/to/wordpress-updater-key.pem \
  batch_update_wordpress_posts.py \
  test_wordpress_connection.py \
  ec2-user@YOUR_INSTANCE_IP:~/wordpress-update/

# Transfer requirements file
scp -i ~/path/to/wordpress-updater-key.pem \
  requirements.txt \
  ec2-user@YOUR_INSTANCE_IP:~/wordpress-update/
```

**Replace:**
- `~/path/to/wordpress-updater-key.pem` with your key file path
- `YOUR_INSTANCE_IP` with your EC2 instance IP
- `ec2-user` with `ubuntu` if using Ubuntu

**Example:**
```bash
scp -i ~/Downloads/wordpress-updater-key.pem \
  -r csv_from_excel/ \
  ec2-user@54.123.45.67:~/wordpress-update/
```

### Step 16: Verify Files on EC2

**Back on EC2:**
```bash
cd ~/wordpress-update
ls -la
ls csv_from_excel/ | wc -l  # Should show ~291 files
```

---

## Part 5: Test Connection

### Step 17: Test WordPress Connection

**On EC2:**
```bash
cd ~/wordpress-update

python3 test_wordpress_connection.py \
  --site "https://foodchannel0.wpcomstaging.com" \
  --username "angela_foodchannel" \
  --app-password "YOUR_APPLICATION_PASSWORD"
```

**Expected:** All tests should pass ✓

### Step 18: Test with Dry Run

```bash
# Create test file
python3 -c "
import csv
with open('csv_from_excel/foodchannel_Food_amp_Drink.csv', 'r', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    rows = [next(reader)]
with open('test_posts.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.DictWriter(f, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)
"

# Test
python3 batch_update_wordpress_posts.py \
  --site "https://foodchannel0.wpcomstaging.com" \
  --username "angela_foodchannel" \
  --app-password "YOUR_APPLICATION_PASSWORD" \
  --file test_posts.csv \
  --dry-run
```

---

## Part 6: Run Full Update

### Step 19: Run in Background with nohup

**On EC2:**
```bash
cd ~/wordpress-update

nohup python3 batch_update_wordpress_posts.py \
  --site "https://foodchannel0.wpcomstaging.com" \
  --username "angela_foodchannel" \
  --app-password "YOUR_APPLICATION_PASSWORD" \
  --file "csv_from_excel/foodchannel_*.csv" \
  --not-found-report not_found_posts.csv \
  --delay 0.5 \
  > update_log.txt 2>&1 &
```

**What this does:**
- `nohup` - Keeps running even if you disconnect
- `> update_log.txt` - Saves output to file
- `2>&1` - Includes errors in log
- `&` - Runs in background

**Note the process ID** (shown after `&`)

### Step 20: Monitor Progress

**Check if it's running:**
```bash
ps aux | grep batch_update
```

**View live log:**
```bash
tail -f update_log.txt
```

**Check progress:**
```bash
# Count how many posts processed (rough estimate)
grep "Progress:" update_log.txt | tail -1

# Check for errors
grep "Error\|✗" update_log.txt | tail -20
```

**Exit tail:** Press `Ctrl+C`

### Step 21: Check Status Anytime

**Reconnect to EC2:**
```bash
ssh -i wordpress-updater-key.pem ec2-user@YOUR_INSTANCE_IP
cd ~/wordpress-update
tail -50 update_log.txt
```

**Check if still running:**
```bash
ps aux | grep python3 | grep batch_update
```

---

## Part 7: Retrieve Results

### Step 22: Download Results

**From your local machine:**

```bash
# Download log file
scp -i ~/path/to/wordpress-updater-key.pem \
  ec2-user@YOUR_INSTANCE_IP:~/wordpress-update/update_log.txt \
  ./

# Download not-found report
scp -i ~/path/to/wordpress-updater-key.pem \
  ec2-user@YOUR_INSTANCE_IP:~/wordpress-update/not_found_posts.csv \
  ./
```

### Step 23: Review Results

```bash
# Check final statistics
tail -50 update_log.txt | grep -A 20 "UPDATE STATISTICS"

# View not-found posts
head -20 not_found_posts.csv
```

---

## Part 8: Cleanup (After Completion)

### Step 24: Stop EC2 Instance (Save Money)

**In AWS Console:**
1. Go to EC2 → Instances
2. Select your instance
3. Click **"Instance state"** → **"Stop instance"**

**Cost saved:** ~$0.01/hour while stopped

### Step 25: Terminate Instance (If Done)

**Only if you're completely finished:**
1. Select instance
2. Click **"Instance state"** → **"Terminate instance"**
3. Confirm

**⚠️ Warning:** This deletes the instance and all data on it!

---

## Quick Reference Commands

### Connect to EC2
```bash
ssh -i wordpress-updater-key.pem ec2-user@YOUR_INSTANCE_IP
```

### Transfer Files
```bash
scp -i wordpress-updater-key.pem -r csv_from_excel/ \
  ec2-user@YOUR_INSTANCE_IP:~/wordpress-update/
```

### Run Update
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
tail -f update_log.txt
```

### Check Status
```bash
ps aux | grep batch_update
```

---

## Troubleshooting

### Can't Connect via SSH

**Check:**
- ✅ Key file permissions: `chmod 400 wordpress-updater-key.pem`
- ✅ Security group allows SSH from your IP
- ✅ Instance is "Running" (not "Stopped")
- ✅ Using correct username (`ec2-user` for Amazon Linux, `ubuntu` for Ubuntu)

### Files Not Transferring

**Check:**
- ✅ Key file path is correct
- ✅ Instance IP is correct
- ✅ Files exist locally
- ✅ Enough disk space on EC2: `df -h`

### Script Stops Running

**Check:**
- ✅ Used `nohup` command
- ✅ Check for errors: `tail update_log.txt`
- ✅ Check if process died: `ps aux | grep python3`

### Rate Limiting Errors

**Solution:**
- Increase delay: `--delay 1.0` or `--delay 2.0`
- Wait and resume later
- Process in smaller batches

---

## Cost Estimate

**For your ~8.5 hour run:**
- **t3.micro:** $0.01/hour × 8.5 = **$0.085** (~$0.09)
- **t3.small:** $0.02/hour × 8.5 = **$0.17** (~$0.20)

**Very affordable!** 💰

---

## Security Best Practices

1. **Don't commit key files** to git
2. **Use IAM roles** instead of hardcoding credentials (advanced)
3. **Restrict security group** to your IP only
4. **Delete key from instance** after setup (optional)
5. **Terminate instance** when done to avoid charges

---

## Alternative: Use AWS Systems Manager Session Manager

If you don't want to manage SSH keys:

1. Install AWS CLI on local machine
2. Use Session Manager plugin
3. Connect without SSH keys

**More complex setup, but more secure.**

---

## Summary

**Time to set up:** ~30-45 minutes  
**Cost:** ~$0.10-0.15 for full run  
**Benefit:** Unattended operation, reliability  

**Worth it if:**
- ✅ You can't leave computer on for 8.5 hours
- ✅ You want to run multiple batches
- ✅ You want guaranteed completion

**Not worth it if:**
- ❌ You can leave computer on overnight
- ❌ You want to monitor closely
- ❌ You don't have AWS account

