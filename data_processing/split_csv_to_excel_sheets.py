#!/usr/bin/env python3
"""
Split CSV file into Excel workbook with separate sheets by category.

Each category gets its own sheet in the Excel file.
"""

import csv
import sys
from pathlib import Path
from collections import defaultdict
import openpyxl
from openpyxl.utils import get_column_letter


def split_csv_to_excel_sheets(input_file, output_file=None):
    """
    Split a CSV file into an Excel workbook with separate sheets by category.
    
    Args:
        input_file: Path to input CSV file
        output_file: Path to output Excel file (default: input_file with .xlsx extension)
    """
    try:
        input_path = Path(input_file)
        if output_file is None:
            output_file = input_path.with_suffix('.xlsx')
        else:
            output_file = Path(output_file)
        
        # Read all rows and group by category
        categories = defaultdict(list)
        fieldnames = None
        
        print(f"Reading {input_file}...")
        with open(input_file, 'r', encoding='utf-8') as infile:
            reader = csv.DictReader(infile)
            fieldnames = list(reader.fieldnames)
            
            if 'category' not in fieldnames:
                print("Error: 'category' column not found in CSV file.")
                return False
            
            row_count = 0
            for row in reader:
                category = row.get('category', '').strip()
                if not category:
                    category = 'Uncategorized'
                
                categories[category].append(row)
                row_count += 1
                
                if row_count % 1000 == 0:
                    print(f"  Processed {row_count} rows...")
        
        print(f"\nFound {len(categories)} categories")
        print(f"Total rows: {row_count}")
        
        # Create Excel workbook
        print(f"\nCreating Excel workbook: {output_file}")
        wb = openpyxl.Workbook()
        
        # Remove default sheet
        if 'Sheet' in wb.sheetnames:
            wb.remove(wb['Sheet'])
        
        # Create a sheet for each category
        sheets_created = []
        for category, rows in sorted(categories.items()):
            # Clean category name for sheet name (Excel sheet names have restrictions)
            # Max 31 characters, no: \ / ? * [ ]
            safe_sheet_name = "".join(c for c in category if c.isalnum() or c in (' ', '-', '_')).strip()
            safe_sheet_name = safe_sheet_name.replace('/', '_').replace('\\', '_').replace('?', '_')
            safe_sheet_name = safe_sheet_name.replace('*', '_').replace('[', '_').replace(']', '_')
            safe_sheet_name = safe_sheet_name[:31]  # Excel limit
            if not safe_sheet_name:
                safe_sheet_name = 'Uncategorized'
            
            # Handle duplicate sheet names
            original_name = safe_sheet_name
            counter = 1
            while safe_sheet_name in [s.title for s in wb.worksheets]:
                safe_sheet_name = f"{original_name[:28]}_{counter}"
                counter += 1
            
            print(f"  Creating sheet: {safe_sheet_name} ({len(rows)} rows)")
            ws = wb.create_sheet(title=safe_sheet_name)
            
            # Write headers
            for col_num, header in enumerate(fieldnames, 1):
                cell = ws.cell(row=1, column=col_num)
                cell.value = header
                cell.font = openpyxl.styles.Font(bold=True)
            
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
                # Set a reasonable width (you can adjust this)
                ws.column_dimensions[col_letter].width = 15
            
            sheets_created.append((category, safe_sheet_name, len(rows)))
        
        # Save workbook
        print(f"\nSaving Excel workbook...")
        wb.save(output_file)
        
        print(f"\n=== Summary ===")
        print(f"Total rows processed: {row_count}")
        print(f"Categories/sheets created: {len(sheets_created)}")
        print(f"Output file: {output_file}")
        print(f"\nTop 10 sheets by row count:")
        for category, sheet_name, count in sorted(sheets_created, key=lambda x: x[2], reverse=True)[:10]:
            print(f"  {sheet_name}: {count} rows")
        
        return True
        
    except FileNotFoundError:
        print(f"Error: File '{input_file}' not found.")
        return False
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Split CSV file into Excel workbook with separate sheets by category'
    )
    
    parser.add_argument('input_file', help='Input CSV file path')
    parser.add_argument('-o', '--output', 
                       help='Output Excel file path (default: input_file.xlsx)')
    
    args = parser.parse_args()
    
    if not Path(args.input_file).exists():
        print(f"Error: File '{args.input_file}' does not exist.")
        sys.exit(1)
    
    success = split_csv_to_excel_sheets(args.input_file, args.output)
    
    if not success:
        sys.exit(1)


if __name__ == '__main__':
    main()

