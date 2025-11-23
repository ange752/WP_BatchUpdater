# Data Processing Scripts

This folder contains scripts that process, modify, or convert CSV and Excel files.

## Scripts

### XML/CSV Conversion
- `xml_to_csv.py` - Converts WordPress XML export to CSV with HTML cleaning

### CSV Cleaning
- `clean_csv_html.py` - Cleans HTML formatting in CSV files

### CSV Splitting
- `split_csv_by_category.py` - Splits CSV files by category into separate files
- `split_csv_to_excel_sheets.py` - Splits CSV into Excel workbook with separate sheets

### Navigation Categories
- `add_navigation_categories.py` - Adds navigation categories to CSV (original version)
- `add_navigation_categories_improved.py` - Enhanced version with better matching
- `batch_add_navigation.py` - Batch processes all CSV files to add navigation
- `batch_add_navigation_improved.py` - Batch version using improved matching

### Excel/CSV Conversion
- `combine_csvs_to_excel.py` - Combines multiple CSV files into Excel workbook
- `combine_csvs_to_excel_clean.py` - Clean version that excludes test files
- `convert_excel_to_csv.py` - Converts Excel workbook to individual CSV files

### Image Processing
- `fix_xlsx_post_image.py` - Fixes post image formulas in Excel files

### Reporting
- `create_comparison_report.py` - Creates comparison reports for navigation matching

## Usage

All scripts can be run from this directory or from the parent directory.

### From data_processing folder:
```bash
cd data_processing
python3 xml_to_csv.py input.xml output.csv
```

### From parent directory:
```bash
python3 data_processing/xml_to_csv.py input.xml output.csv
```

## Typical Workflow

1. **Convert XML to CSV:**
   ```bash
   python3 data_processing/xml_to_csv.py export.xml posts.csv
   ```

2. **Clean HTML in CSV:**
   ```bash
   python3 data_processing/clean_csv_html.py input.csv output.csv
   ```

3. **Split by category:**
   ```bash
   python3 data_processing/split_csv_by_category.py posts.csv output_dir/
   ```

4. **Add navigation categories:**
   ```bash
   python3 data_processing/batch_add_navigation.py
   ```

5. **Combine to Excel:**
   ```bash
   python3 data_processing/combine_csvs_to_excel.py csv_dir/ output.xlsx
   ```

6. **Convert Excel back to CSV:**
   ```bash
   python3 data_processing/convert_excel_to_csv.py workbook.xlsx output_dir/
   ```
