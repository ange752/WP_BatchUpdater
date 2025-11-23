#!/usr/bin/env python3
"""
Combine all CSV files into an Excel workbook with separate sheets.

Each CSV file becomes a separate sheet in the Excel workbook.
"""

import csv
import sys
from pathlib import Path
import glob
import openpyxl
from openpyxl.utils import get_column_letter
from openpyxl.styles import Font


def clean_sheet_name(name):
    """
    Clean a name to be a valid Excel sheet name.
    
    Excel sheet names:
    - Max 31 characters
    - Cannot contain: \ / ? * [ ]
    - Cannot be empty
    """
    # Remove invalid characters
    invalid_chars = ['\\', '/', '?', '*', '[', ']']
    for char in invalid_chars:
        name = name.replace(char, '_')
    
    # Truncate to 31 characters
    if len(name) > 31:
        name = name[:31]
    
    # Ensure not empty
    if not name:
        name = 'Sheet'
    
    return name


def combine_csvs_to_excel(csv_pattern, output_file):
    """
    Combine all CSV files matching the pattern into an Excel workbook.
    
    Args:
        csv_pattern: Glob pattern to match CSV files (e.g., 'foodchannel_*.csv')
        output_file: Path to output Excel file
    """
    # Get all CSV files
    csv_files = sorted(glob.glob(csv_pattern))
    
    # Exclude the nav file if it exists
    csv_files = [f for f in csv_files if not f.endswith('_nav.csv')]
    
    if not csv_files:
        print(f"No CSV files found matching pattern: {csv_pattern}")
        return False
    
    print(f"Found {len(csv_files)} CSV files to combine")
    print(f"Output file: {output_file}\n")
    
    # Create Excel workbook
    wb = openpyxl.Workbook()
    
    # Remove default sheet
    if 'Sheet' in wb.sheetnames:
        wb.remove(wb['Sheet'])
    
    sheets_created = []
    total_rows = 0
    
    for i, csv_file in enumerate(csv_files, 1):
        csv_path = Path(csv_file)
        sheet_name = clean_sheet_name(csv_path.stem)
        
        # Handle duplicate sheet names
        original_name = sheet_name
        counter = 1
        while sheet_name in [s.title for s in wb.worksheets]:
            sheet_name = f"{original_name[:28]}_{counter}"
            counter += 1
        
        print(f"[{i}/{len(csv_files)}] Adding {csv_path.name} as sheet '{sheet_name}'...")
        
        try:
            # Read CSV file
            with open(csv_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                fieldnames = list(reader.fieldnames)
                rows = list(reader)
            
            if not rows:
                print(f"  Warning: {csv_file} is empty, skipping...")
                continue
            
            # Create sheet
            ws = wb.create_sheet(title=sheet_name)
            
            # Write headers
            for col_num, header in enumerate(fieldnames, 1):
                cell = ws.cell(row=1, column=col_num)
                cell.value = header
                cell.font = Font(bold=True)
            
            # Write rows
            for row_num, row_data in enumerate(rows, 2):
                for col_num, header in enumerate(fieldnames, 1):
                    value = row_data.get(header, '')
                    # Handle very long text (Excel cell limit is 32,767 characters)
                    if isinstance(value, str) and len(value) > 32767:
                        value = value[:32767]
                    ws.cell(row=row_num, column=col_num).value = value
            
            # Auto-adjust column widths (approximate)
            for col_num, header in enumerate(fieldnames, 1):
                col_letter = get_column_letter(col_num)
                # Set a reasonable width
                ws.column_dimensions[col_letter].width = 15
            
            sheets_created.append((csv_path.name, sheet_name, len(rows)))
            total_rows += len(rows)
            
            print(f"  ✓ Added {len(rows)} rows")
        
        except Exception as e:
            print(f"  ✗ Error processing {csv_file}: {e}")
            import traceback
            traceback.print_exc()
            continue
    
    # Save workbook
    print(f"\nSaving Excel workbook...")
    try:
        wb.save(output_file)
        print(f"✓ Saved to {output_file}")
    except Exception as e:
        print(f"✗ Error saving workbook: {e}")
        return False
    
    # Summary
    print(f"\n{'='*60}")
    print(f"Summary:")
    print(f"  CSV files processed: {len(sheets_created)}")
    print(f"  Total rows: {total_rows:,}")
    print(f"  Sheets created: {len(sheets_created)}")
    print(f"  Output file: {output_file}")
    print(f"\nTop 10 sheets by row count:")
    for filename, sheet_name, count in sorted(sheets_created, key=lambda x: x[2], reverse=True)[:10]:
        print(f"  {sheet_name}: {count:,} rows")
    
    return True


def main():
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Combine CSV files into Excel workbook with separate sheets'
    )
    
    parser.add_argument('-p', '--pattern', default='foodchannel_*.csv',
                       help='CSV file pattern (default: foodchannel_*.csv)')
    parser.add_argument('-o', '--output', default='foodchannel_combined.xlsx',
                       help='Output Excel file (default: foodchannel_combined.xlsx)')
    
    args = parser.parse_args()
    
    success = combine_csvs_to_excel(args.pattern, args.output)
    
    if not success:
        sys.exit(1)


if __name__ == '__main__':
    main()

