#!/usr/bin/env python3
"""
Combine CSV files into Excel workbook, excluding test files.
"""

import csv
import sys
from pathlib import Path
import glob
import openpyxl
from openpyxl.utils import get_column_letter
from openpyxl.styles import Font


def clean_sheet_name(name):
    """Clean a name to be a valid Excel sheet name."""
    invalid_chars = ['\\', '/', '?', '*', '[', ']']
    for char in invalid_chars:
        name = name.replace(char, '_')
    if len(name) > 31:
        name = name[:31]
    if not name:
        name = 'Sheet'
    return name


def combine_csvs_to_excel(csv_pattern, output_file, exclude_patterns=None):
    """Combine CSV files into Excel workbook."""
    if exclude_patterns is None:
        exclude_patterns = ['_nav.csv', 'test', 'improved', '_with_nav', '_temp']
    
    csv_files = sorted(glob.glob(csv_pattern))
    
    # Exclude test files and nav file
    csv_files = [
        f for f in csv_files 
        if not any(exclude in f.lower() for exclude in exclude_patterns)
        and not f.endswith('_nav.csv')
    ]
    
    if not csv_files:
        print(f"No CSV files found matching pattern: {csv_pattern}")
        return False
    
    print(f"Found {len(csv_files)} CSV files to combine (excluding test files)")
    print(f"Output file: {output_file}\n")
    
    wb = openpyxl.Workbook()
    if 'Sheet' in wb.sheetnames:
        wb.remove(wb['Sheet'])
    
    sheets_created = []
    total_rows = 0
    
    for i, csv_file in enumerate(csv_files, 1):
        csv_path = Path(csv_file)
        sheet_name = clean_sheet_name(csv_path.stem)
        
        # Handle duplicates
        original_name = sheet_name
        counter = 1
        while sheet_name in [s.title for s in wb.worksheets]:
            sheet_name = f"{original_name[:28]}_{counter}"
            counter += 1
        
        if i % 50 == 0:
            print(f"[{i}/{len(csv_files)}] Adding {csv_path.name}...")
        
        try:
            with open(csv_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                fieldnames = list(reader.fieldnames)
                rows = list(reader)
            
            if not rows:
                continue
            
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
                    if isinstance(value, str) and len(value) > 32767:
                        value = value[:32767]
                    ws.cell(row=row_num, column=col_num).value = value
            
            # Set column widths
            for col_num, header in enumerate(fieldnames, 1):
                col_letter = get_column_letter(col_num)
                ws.column_dimensions[col_letter].width = 15
            
            sheets_created.append((csv_path.name, sheet_name, len(rows)))
            total_rows += len(rows)
        
        except Exception as e:
            print(f"  ✗ Error processing {csv_file}: {e}")
            continue
    
    print(f"\nSaving Excel workbook...")
    wb.save(output_file)
    print(f"✓ Saved to {output_file}")
    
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


if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='Combine CSV files into Excel workbook')
    parser.add_argument('-p', '--pattern', default='foodchannel_*.csv',
                       help='CSV file pattern (default: foodchannel_*.csv)')
    parser.add_argument('-o', '--output', default='foodchannel_all_with_navigation.xlsx',
                       help='Output Excel file')
    
    args = parser.parse_args()
    combine_csvs_to_excel(args.pattern, args.output)

