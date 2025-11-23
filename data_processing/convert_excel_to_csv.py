#!/usr/bin/env python3
"""
Convert Excel workbook to CSV files, one per sheet.

Properly handles the navigation column with semicolon-separated values.
"""

import csv
import sys
import openpyxl
from pathlib import Path
import argparse
import re


def clean_filename(name):
    """Clean a name to be a valid filename."""
    # Remove invalid characters
    invalid_chars = r'[<>:"/\\|?*]'
    name = re.sub(invalid_chars, '_', name)
    # Remove leading/trailing spaces and dots
    name = name.strip(' .')
    # Limit length
    if len(name) > 200:
        name = name[:200]
    return name or 'Sheet'


def convert_excel_to_csv(excel_file, output_dir=None, preserve_navigation=True):
    """
    Convert Excel workbook to CSV files, one per sheet.
    
    Args:
        excel_file: Path to Excel file
        output_dir: Output directory (default: same as Excel file)
        preserve_navigation: If True, ensure navigation column is properly quoted
    """
    excel_path = Path(excel_file)
    
    if not excel_path.exists():
        print(f"Error: File '{excel_file}' not found.")
        return False
    
    if output_dir is None:
        output_dir = excel_path.parent
    else:
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"Reading Excel workbook: {excel_file}")
    
    try:
        wb = openpyxl.load_workbook(excel_file, data_only=True)
    except Exception as e:
        print(f"Error opening Excel file: {e}")
        return False
    
    print(f"Found {len(wb.sheetnames)} sheet(s)")
    
    files_created = []
    total_rows = 0
    
    for sheet_name in wb.sheetnames:
        print(f"\nProcessing sheet: {sheet_name}")
        ws = wb[sheet_name]
        
        # Read headers from first row
        headers = []
        for cell in ws[1]:
            header_value = cell.value
            if header_value is None:
                header_value = f'Column{len(headers) + 1}'
            headers.append(str(header_value).strip())
        
        if not headers:
            print(f"  ⚠ Skipping empty sheet: {sheet_name}")
            continue
        
        # Find navigation column index
        navigation_col_idx = None
        if preserve_navigation:
            for i, header in enumerate(headers):
                if header.lower() == 'navigation':
                    navigation_col_idx = i
                    break
        
        # Read data rows
        rows = []
        for row in ws.iter_rows(min_row=2, values_only=True):
            if not any(row):  # Skip completely empty rows
                continue
            
            row_dict = {}
            for i, value in enumerate(row):
                header = headers[i] if i < len(headers) else f'Column{i+1}'
                
                # Convert value to string, handle None
                if value is None:
                    cell_value = ''
                elif isinstance(value, (int, float)):
                    # Preserve numbers as strings (don't convert to scientific notation)
                    if isinstance(value, float) and value.is_integer():
                        cell_value = str(int(value))
                    else:
                        cell_value = str(value)
                else:
                    cell_value = str(value)
                
                row_dict[header] = cell_value
            
            rows.append(row_dict)
        
        if not rows:
            print(f"  ⚠ No data rows found in sheet: {sheet_name}")
            continue
        
        # Create CSV filename
        safe_sheet_name = clean_filename(sheet_name)
        csv_filename = output_dir / f"{safe_sheet_name}.csv"
        
        # Handle duplicate filenames
        original_filename = csv_filename
        counter = 1
        while csv_filename.exists():
            csv_filename = output_dir / f"{safe_sheet_name}_{counter}.csv"
            counter += 1
        
        print(f"  Writing {len(rows)} rows to {csv_filename.name}...")
        
        # Write CSV with proper handling of navigation column
        try:
            with open(csv_filename, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=headers, quoting=csv.QUOTE_MINIMAL)
                writer.writeheader()
                
                for row in rows:
                    # Ensure navigation column is properly handled
                    if preserve_navigation and navigation_col_idx is not None:
                        nav_value = row.get('navigation', '')
                        # If navigation contains semicolons, it will be automatically quoted by csv.DictWriter
                        # But we want to make sure it's preserved correctly
                        if nav_value and ';' in nav_value:
                            # The CSV writer will automatically quote fields containing special characters
                            # This is correct behavior - the semicolons will be preserved
                            pass
                    
                    writer.writerow(row)
            
            files_created.append((sheet_name, csv_filename, len(rows)))
            total_rows += len(rows)
            print(f"  ✓ Created {csv_filename.name}")
        
        except Exception as e:
            print(f"  ✗ Error writing CSV: {e}")
            continue
    
    # Summary
    print("\n" + "=" * 60)
    print("CONVERSION SUMMARY")
    print("=" * 60)
    print(f"Excel file: {excel_file}")
    print(f"Output directory: {output_dir}")
    print(f"Sheets processed: {len(files_created)}")
    print(f"Total rows: {total_rows:,}")
    print(f"CSV files created: {len(files_created)}")
    
    if files_created:
        print(f"\nFiles created:")
        for sheet_name, csv_file, row_count in files_created[:10]:
            print(f"  {csv_file.name}: {row_count:,} rows")
        if len(files_created) > 10:
            print(f"  ... and {len(files_created) - 10} more files")
    
    return True


def verify_navigation_column(csv_file):
    """Verify that navigation column is properly preserved in CSV."""
    print(f"\nVerifying navigation column in: {csv_file}")
    
    try:
        with open(csv_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            rows = list(reader)
        
        if not rows:
            print("  ⚠ No rows found")
            return
        
        nav_column_found = 'navigation' in rows[0]
        if not nav_column_found:
            print("  ⚠ Navigation column not found")
            return
        
        print(f"  ✓ Navigation column found")
        
        # Check a few rows with multiple categories
        multi_cat_rows = 0
        for i, row in enumerate(rows[:20], 1):  # Check first 20 rows
            nav = row.get('navigation', '').strip()
            if nav and ';' in nav:
                categories = [c.strip() for c in nav.split(';') if c.strip()]
                if len(categories) > 1:
                    multi_cat_rows += 1
                    if multi_cat_rows <= 3:  # Show first 3 examples
                        print(f"  Example row {i}: {len(categories)} categories")
                        print(f"    {nav[:80]}...")
        
        if multi_cat_rows > 0:
            print(f"  ✓ Found {multi_cat_rows} rows with multiple categories (in first 20 rows)")
        else:
            print(f"  ℹ No rows with multiple categories found (in first 20 rows)")
    
    except Exception as e:
        print(f"  ✗ Error verifying: {e}")


def main():
    parser = argparse.ArgumentParser(
        description='Convert Excel workbook to CSV files, one per sheet',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Convert Excel to CSV files in same directory
  python convert_excel_to_csv.py foodchannel_all_with_navigation_clean.xlsx
  
  # Convert to specific output directory
  python convert_excel_to_csv.py foodchannel_all_with_navigation_clean.xlsx -o csv_output/
  
  # Convert and verify navigation column
  python convert_excel_to_csv.py foodchannel_all_with_navigation_clean.xlsx --verify
  
  # Convert specific sheet only (by modifying script or using openpyxl directly)
        """
    )
    
    parser.add_argument('excel_file', help='Excel file to convert (.xlsx)')
    parser.add_argument('-o', '--output-dir',
                       help='Output directory for CSV files (default: same as Excel file)')
    parser.add_argument('--verify', action='store_true',
                       help='Verify navigation column after conversion')
    parser.add_argument('--no-preserve-nav', action='store_true',
                       help='Disable special handling of navigation column')
    
    args = parser.parse_args()
    
    success = convert_excel_to_csv(
        args.excel_file,
        output_dir=args.output_dir,
        preserve_navigation=not args.no_preserve_nav
    )
    
    if success and args.verify:
        # Verify first CSV file created
        excel_path = Path(args.excel_file)
        output_dir = Path(args.output_dir) if args.output_dir else excel_path.parent
        
        # Find first CSV file
        csv_files = sorted(output_dir.glob('*.csv'))
        if csv_files:
            verify_navigation_column(csv_files[0])
    
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()

