#!/bin/bash

# EC2 Setup Script
# Run this ON THE EC2 INSTANCE after connecting via SSH

echo "=========================================="
echo "EC2 WordPress Batch Update Setup"
echo "=========================================="
echo ""

# Detect OS
if [ -f /etc/os-release ]; then
    . /etc/os-release
    OS=$ID
else
    echo "Cannot detect OS"
    exit 1
fi

echo "Detected OS: $OS"
echo ""

# Update system
echo "Step 1: Updating system..."
if [ "$OS" = "amzn" ] || [ "$OS" = "amazon" ]; then
    sudo yum update -y
    echo "Step 2: Installing Python 3..."
    sudo yum install python3 python3-pip -y
elif [ "$OS" = "ubuntu" ] || [ "$OS" = "debian" ]; then
    sudo apt update
    sudo apt upgrade -y
    echo "Step 2: Installing Python 3..."
    sudo apt install python3 python3-pip -y
else
    echo "Unsupported OS. Please install Python 3 manually."
    exit 1
fi

# Install Python packages
echo ""
echo "Step 3: Installing Python packages..."
pip3 install requests openpyxl --user

# Verify installation
echo ""
echo "Step 4: Verifying installation..."
python3 -c "import requests, openpyxl; print('✓ All packages installed successfully')" || {
    echo "✗ Package installation failed"
    exit 1
}

# Create directory
echo ""
echo "Step 5: Creating workspace..."
mkdir -p ~/wordpress-update
cd ~/wordpress-update

echo ""
echo "=========================================="
echo "Setup Complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Transfer files from your local machine:"
echo "   scp -i your-key.pem -r csv_from_excel/ ec2-user@YOUR_IP:~/wordpress-update/"
echo "   scp -i your-key.pem batch_update_wordpress_posts.py ec2-user@YOUR_IP:~/wordpress-update/"
echo ""
echo "2. Test connection:"
echo "   python3 test_wordpress_connection.py --site YOUR_SITE --username USER --app-password PASS"
echo ""
echo "3. Run update:"
echo "   nohup python3 batch_update_wordpress_posts.py ... > update_log.txt 2>&1 &"
echo ""

