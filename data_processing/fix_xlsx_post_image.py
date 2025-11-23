#!/usr/bin/env python3
"""
Fix post_image column in XLSX files by removing leading backtick/apostrophe.

This script processes Excel files and removes the first character from cells
in the post_image column if it's not "=".
"""

import openpyxl
import sys
from pathlib import Path


def fix_post_image_column(xlsx_file, output_file=None):
    """
    Remove leading backtick/apostrophe from post_image column in XLSX file.
    
    Args:
        xlsx_file: Path to input XLSX file
        output_file: Path to output XLSX file (if None, overwrites input)
    """
    try:
        print(f"Loading {xlsx_file}...")
        wb = openpyxl.load_workbook(xlsx_file)
        ws = wb.active
        
        print(f"Sheet: {ws.title}")
        print(f"Rows: {ws.max_row}, Columns: {ws.max_column}")
        
        # Find post_image column
        headers = [cell.value for cell in ws[1]]
        image_col_index = None
        
        for i, header in enumerate(headers):
            if header and 'post_image' in str(header).lower():
                image_col_index = i + 1
                break
        
        if image_col_index is None:
            print("ERROR: post_image column not found!")
            print("Available columns:")
            for i, h in enumerate(headers[:20], 1):
                if h:
                    print(f"  {i}: {h}")
            return False
        
        print(f"✓ Found post_image column at column {image_col_index}")
        
        # Process each row (skip header)
        modified = 0
        total_rows = ws.max_row - 1
        
        for row_num in range(2, ws.max_row + 1):
            cell = ws.cell(row=row_num, column=image_col_index)
            cell_value = cell.value
            
            # Debug first 5 rows
            if row_num <= 6:
                print(f"\n--- Row {row_num} ---")
                print(f"Value type: {type(cell_value)}")
                print(f"Value: {repr(cell_value)}")
                if cell_value and isinstance(cell_value, str):
                    print(f"First char: {repr(cell_value[0])} (code: {ord(cell_value[0])})")
                    print(f"Starts with =: {cell_value.startswith('=')}")
            
            # Process string values
            # Check cell data type - if it's 's' (string/text), it might have a leading apostrophe
            if cell_value and isinstance(cell_value, str) and len(cell_value) > 0:
                # Check if cell is stored as text (data_type 's' means string)
                # Excel stores formulas with apostrophes as text strings
                cell_data_type = cell.data_type
                
                # Convert to string and check first character
                value_str = str(cell_value)
                first_char = value_str[0] if len(value_str) > 0 else ''
                first_char_code = ord(first_char) if first_char else 0
                
                # Debug first few
                if row_num <= 6:
                    print(f"  Data type: {cell_data_type}")
                    print(f"  Value repr: {repr(cell_value)}")
                    print(f"  Value str: {value_str}")
                    print(f"  First char code: {first_char_code}")
                
                # Check if first character is "=" (code 61)
                # Also check if it's stored as text but starts with apostrophe (code 39)
                if first_char_code == 39:  # Apostrophe
                    # Remove apostrophe
                    clean_value = value_str[1:]
                    cell.value = clean_value
                    cell.data_type = 'f'  # Set as formula
                    modified += 1
                    
                    print(f"✓ MODIFYING Row {row_num}: Removed apostrophe (code 39)")
                    print(f"  Before: {value_str[:60]}...")
                    print(f"  After:  {clean_value[:60]}...")
                elif first_char_code != 61:  # Not "=" and not apostrophe
                    # Remove first character
                    clean_value = value_str[1:]
                    cell.value = clean_value
                    if cell_data_type == 's':
                        cell.data_type = 'f'  # Set as formula if it was text
                    modified += 1
                    
                    if row_num <= 10:
                        print(f"✓ MODIFYING Row {row_num}: Removed '{first_char}' (code {first_char_code})")
                        print(f"  Before: {value_str[:60]}...")
                        print(f"  After:  {clean_value[:60]}...")
                elif cell_data_type == 's' and first_char_code == 61:
                    # It's stored as text but starts with "=" - convert to formula
                    cell.data_type = 'f'
                    modified += 1
                    if row_num <= 10:
                        print(f"✓ CONVERTING Row {row_num}: Changed from text to formula")
            
            # Progress update
            if row_num % 1000 == 0:
                print(f"Progress: Processed {row_num - 1} of {total_rows} rows (modified {modified} so far)...")
        
        print(f"\n=== Processing complete ===")
        print(f"Total rows processed: {total_rows}")
        print(f"Cells modified: {modified}")
        
        # Save the file
        if output_file is None:
            output_file = xlsx_file
        
        print(f"\nSaving to {output_file}...")
        wb.save(output_file)
        print(f"✓ Successfully saved!")
        
        return True
        
    except FileNotFoundError:
        print(f"Error: File '{xlsx_file}' not found.")
        return False
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Remove leading backtick/apostrophe from post_image column in XLSX files'
    )
    
    parser.add_argument('input_file', help='Input XLSX file path')
    parser.add_argument('-o', '--output', 
                       help='Output XLSX file path (default: overwrites input)')
    
    args = parser.parse_args()
    
    if not Path(args.input_file).exists():
        print(f"Error: File '{args.input_file}' does not exist.")
        sys.exit(1)
    
    success = fix_post_image_column(args.input_file, args.output)
    
    if not success:
        sys.exit(1)


if __name__ == '__main__':
    main()

