# Excel to CSV Converter

This script converts Excel workbooks to CSV files, properly handling the navigation column with semicolon-separated values.

## Why Convert Excel to CSV?

**Advantages:**
1. ✅ **Simpler format** - CSV is plain text, easier to inspect and debug
2. ✅ **Better compatibility** - Works with all tools and scripts
3. ✅ **Proper handling** - Navigation column with semicolons is correctly quoted
4. ✅ **One file per sheet** - Each Excel sheet becomes a separate CSV file
5. ✅ **Easier to process** - Can use glob patterns like `foodchannel_*.csv`

**The navigation column is preserved correctly:**
- Semicolon-separated values like `"Beef; Thanksgiving; 30 minutes or less"` are properly quoted
- CSV reader will correctly parse them as a single field
- Multiple categories are preserved as a list

## Usage

### Basic Conversion

```bash
# Convert Excel to CSV files in same directory
python convert_excel_to_csv.py foodchannel_all_with_navigation_clean.xlsx
```

### Output to Specific Directory

```bash
# Convert to csv_output/ directory
python convert_excel_to_csv.py foodchannel_all_with_navigation_clean.xlsx -o csv_output/
```

### Verify Navigation Column

```bash
# Convert and verify navigation column is preserved
python convert_excel_to_csv.py foodchannel_all_with_navigation_clean.xlsx -o csv_output/ --verify
```

## Output

- **One CSV file per Excel sheet**
- Files named after sheet names (cleaned for filesystem compatibility)
- Navigation column properly quoted if it contains semicolons
- All data preserved exactly as in Excel

## Example Output

```
Reading Excel workbook: foodchannel_all_with_navigation_clean.xlsx
Found 291 sheet(s)

Processing sheet: foodchannel_Food_amp_Drink
  Writing 269 rows to foodchannel_Food_amp_Drink.csv...
  ✓ Created foodchannel_Food_amp_Drink.csv

============================================================
CONVERSION SUMMARY
============================================================
Excel file: foodchannel_all_with_navigation_clean.xlsx
Output directory: csv_from_excel
Sheets processed: 291
Total rows: 20,668
CSV files created: 291
```

## Navigation Column Handling

The script ensures the navigation column is properly handled:

**Input (Excel):**
```
navigation
Beef; Thanksgiving; 30 minutes or less
Chicken; Breakfast
```

**Output (CSV):**
```csv
navigation
"Beef; Thanksgiving; 30 minutes or less"
Chicken; Breakfast
```

The CSV format automatically quotes fields containing special characters (like semicolons), so:
- ✅ Multiple categories are preserved as a single field
- ✅ CSV readers will correctly parse them
- ✅ The WordPress update script will correctly split them by `;`

## Using with WordPress Update Script

After conversion, you can use the CSV files with the WordPress update script:

```bash
# Process all CSV files
python batch_update_wordpress_posts.py \
  --site https://yoursite.com \
  --username admin \
  --app-password your_password \
  --file "csv_from_excel/foodchannel_*.csv"
```

## Verification

The `--verify` flag checks that:
- Navigation column exists
- Multiple categories are preserved
- Semicolons are properly handled

Example verification output:
```
Verifying navigation column in: csv_from_excel/foodchannel_Food_amp_Drink.csv
  ✓ Navigation column found
  ✓ Found 15 rows with multiple categories (in first 20 rows)
  Example row 1: 2 categories
    Pork; Breakfast
```

## File Naming

- Sheet names are cleaned for filesystem compatibility
- Invalid characters are replaced with underscores
- Duplicate names get a numeric suffix (e.g., `Sheet_1.csv`)

## Tips

1. **Test first**: Convert one sheet or a small workbook first
2. **Verify**: Use `--verify` to ensure navigation column is correct
3. **Backup**: Keep your original Excel file as backup
4. **Process in batches**: For large workbooks, process specific sheets if needed

