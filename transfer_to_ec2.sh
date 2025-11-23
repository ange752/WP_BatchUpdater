#!/bin/bash

# Transfer Files to EC2 Script
# Run this FROM YOUR LOCAL MACHINE (not on EC2)

# ============================================
# CONFIGURATION - EDIT THESE VALUES
# ============================================
EC2_KEY_FILE="~/path/to/wordpress-updater-key.pem"
EC2_IP="YOUR_EC2_INSTANCE_IP"
EC2_USER="ec2-user"  # Use "ubuntu" for Ubuntu instances
LOCAL_PROJECT_DIR="/Users/angela/WordpressStuff"
# ============================================

echo "=========================================="
echo "Transferring Files to EC2"
echo "=========================================="
echo ""

# Check if key file exists
if [ ! -f "$EC2_KEY_FILE" ]; then
    echo "✗ Error: Key file not found: $EC2_KEY_FILE"
    echo "Please update EC2_KEY_FILE in this script"
    exit 1
fi

# Set permissions on key file
chmod 400 "$EC2_KEY_FILE"

echo "Step 1: Creating directory on EC2..."
ssh -i "$EC2_KEY_FILE" "$EC2_USER@$EC2_IP" "mkdir -p ~/wordpress-update"

echo ""
echo "Step 2: Transferring CSV files..."
scp -i "$EC2_KEY_FILE" \
    -r "$LOCAL_PROJECT_DIR/csv_from_excel/" \
    "$EC2_USER@$EC2_IP:~/wordpress-update/"

echo ""
echo "Step 3: Transferring Python scripts..."
scp -i "$EC2_KEY_FILE" \
    "$LOCAL_PROJECT_DIR/batch_update_wordpress_posts.py" \
    "$LOCAL_PROJECT_DIR/test_wordpress_connection.py" \
    "$EC2_USER@$EC2_IP:~/wordpress-update/"

echo ""
echo "Step 4: Transferring requirements file..."
scp -i "$EC2_KEY_FILE" \
    "$LOCAL_PROJECT_DIR/requirements.txt" \
    "$EC2_USER@$EC2_IP:~/wordpress-update/"

echo ""
echo "Step 5: Verifying files on EC2..."
ssh -i "$EC2_KEY_FILE" "$EC2_USER@$EC2_IP" << 'EOF'
cd ~/wordpress-update
echo "Files transferred:"
ls -la
echo ""
echo "CSV files:"
ls csv_from_excel/ | wc -l
echo "files found"
EOF

echo ""
echo "=========================================="
echo "Transfer Complete!"
echo "=========================================="
echo ""
echo "Next: Connect to EC2 and run setup:"
echo "  ssh -i $EC2_KEY_FILE $EC2_USER@$EC2_IP"
echo "  cd ~/wordpress-update"
echo "  bash <(curl -s https://raw.githubusercontent.com/your-repo/ec2_setup_script.sh)"
echo ""
echo "Or run the setup script manually:"
echo "  scp -i $EC2_KEY_FILE ec2_setup_script.sh $EC2_USER@$EC2_IP:~/wordpress-update/"
echo "  ssh -i $EC2_KEY_FILE $EC2_USER@$EC2_IP 'cd ~/wordpress-update && bash ec2_setup_script.sh'"
echo ""

