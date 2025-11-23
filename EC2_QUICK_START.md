# EC2 Quick Start - 5 Minute Setup

## Prerequisites
- AWS account
- EC2 instance launched (t3.micro recommended)
- Key pair downloaded (.pem file)

---

## Quick Setup (Copy-Paste Commands)

### 1. Connect to EC2

```bash
ssh -i ~/path/to/your-key.pem ec2-user@YOUR_EC2_IP
```

### 2. Run Setup Script (On EC2)

```bash
# Update and install Python
sudo yum update -y && sudo yum install python3 python3-pip -y

# Install packages
pip3 install requests openpyxl --user

# Create directory
mkdir -p ~/wordpress-update && cd ~/wordpress-update
```

### 3. Transfer Files (From Your Local Machine)

**Open a NEW terminal on your local machine:**

```bash
cd /Users/angela/WordpressStuff

# Transfer CSV files
scp -i ~/path/to/your-key.pem -r csv_from_excel/ \
  ec2-user@YOUR_EC2_IP:~/wordpress-update/

# Transfer scripts
scp -i ~/path/to/your-key.pem \
  batch_update_wordpress_posts.py \
  test_wordpress_connection.py \
  ec2-user@YOUR_EC2_IP:~/wordpress-update/
```

### 4. Test Connection (On EC2)

```bash
cd ~/wordpress-update

python3 test_wordpress_connection.py \
  --site "https://foodchannel0.wpcomstaging.com" \
  --username "angela_foodchannel" \
  --app-password "3QVz 2HT4 SInk wtD6 zu3R PzfM"
```

### 5. Run Update (On EC2)

```bash
nohup python3 batch_update_wordpress_posts.py \
  --site "https://foodchannel0.wpcomstaging.com" \
  --username "angela_foodchannel" \
  --app-password "3QVz 2HT4 SInk wtD6 zu3R PzfM" \
  --file "csv_from_excel/foodchannel_*.csv" \
  --not-found-report not_found.csv \
  > update_log.txt 2>&1 &
```

### 6. Monitor Progress

```bash
# Watch live log
tail -f update_log.txt

# Check if running
ps aux | grep batch_update

# Check progress
grep "Progress:" update_log.txt | tail -5
```

---

## Time Estimate

- **Setup:** 5-10 minutes
- **File transfer:** 2-5 minutes (depends on connection)
- **Processing:** ~8.5 hours (runs unattended)
- **Total:** ~9 hours (mostly unattended)

---

## Cost

- **t3.micro:** ~$0.09 for 8.5 hours
- **t3.small:** ~$0.17 for 8.5 hours

---

## Quick Commands Reference

```bash
# Connect
ssh -i key.pem ec2-user@IP

# Transfer files
scp -i key.pem -r csv_from_excel/ ec2-user@IP:~/wordpress-update/

# Run update
nohup python3 batch_update_wordpress_posts.py ... > log.txt 2>&1 &

# Monitor
tail -f log.txt

# Download results
scp -i key.pem ec2-user@IP:~/wordpress-update/not_found.csv ./
```

---

## Full Guide

See `EC2_SETUP_GUIDE.md` for detailed instructions.

