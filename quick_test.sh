#!/bin/bash

# Quick Test Script for WordPress Batch Update
# Edit the configuration below before running

# ============================================
# CONFIGURATION - EDIT THESE VALUES
# ============================================
SITE="https://foodchannel0.wpcomstaging.com"
USERNAME="angela_foodchannel"
APP_PASSWORD="3QVz 2HT4 SInk wtD6 zu3R PzfM"
# ============================================

echo "=========================================="
echo "WordPress Batch Update - Quick Test"
echo "=========================================="
echo ""

# Check if test file exists
if [ ! -f "csv_from_excel/foodchannel_Food_amp_Drink.csv" ]; then
    echo "Error: CSV files not found in csv_from_excel/"
    echo "Please run the Excel to CSV conversion first"
    exit 1
fi

echo "=== Step 1: Testing WordPress Connection ==="
python test_wordpress_connection.py \
  --site "$SITE" \
  --username "$USERNAME" \
  --app-password "$APP_PASSWORD"

if [ $? -ne 0 ]; then
    echo ""
    echo "❌ Connection test failed!"
    echo "Please check:"
    echo "  - Site URL is correct"
    echo "  - Username is correct"
    echo "  - Application Password is correct (not regular password)"
    exit 1
fi

echo ""
echo "=== Step 2: Creating Test File ==="
head -3 csv_from_excel/foodchannel_Food_amp_Drink.csv > test_posts.csv
echo "✓ Created test_posts.csv with 2 test posts"
echo ""

echo "=== Step 3: Dry Run Test (No Changes Will Be Made) ==="
echo ""
python batch_update_wordpress_posts.py \
  --site "$SITE" \
  --username "$USERNAME" \
  --app-password "$APP_PASSWORD" \
  --file test_posts.csv \
  --dry-run

echo ""
echo "=========================================="
echo "Test Complete!"
echo "=========================================="
echo ""
echo "If the dry-run looks good:"
echo "  1. Review the output above"
echo "  2. Check that posts were found"
echo "  3. Verify categories are correct"
echo ""
echo "To actually update posts, run:"
echo "  python batch_update_wordpress_posts.py \\"
echo "    --site \"$SITE\" \\"
echo "    --username \"$USERNAME\" \\"
echo "    --app-password \"$APP_PASSWORD\" \\"
echo "    --file test_posts.csv"
echo ""
echo "Then verify in WordPress that categories were added correctly."

