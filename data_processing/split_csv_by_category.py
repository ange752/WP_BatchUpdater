#!/usr/bin/env python3
"""
Split CSV file into separate files by category.

Each category gets its own CSV file.
"""

import csv
import sys
from pathlib import Path
from collections import defaultdict


def split_csv_by_category(input_file, output_dir=None):
    """
    Split a CSV file into separate files by category.
    
    Args:
        input_file: Path to input CSV file
        output_dir: Directory for output files (default: same as input file)
    """
    try:
        input_path = Path(input_file)
        if output_dir is None:
            output_dir = input_path.parent
        else:
            output_dir = Path(output_dir)
            output_dir.mkdir(parents=True, exist_ok=True)
        
        # Read all rows and group by category
        categories = defaultdict(list)
        fieldnames = None
        
        print(f"Reading {input_file}...")
        with open(input_file, 'r', encoding='utf-8') as infile:
            reader = csv.DictReader(infile)
            fieldnames = reader.fieldnames
            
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
        
        print(f"\nFound {len(categories)} categories:")
        for cat, rows in sorted(categories.items()):
            print(f"  {cat}: {rows} rows")
        
        # Write separate CSV file for each category
        base_name = input_path.stem
        files_created = []
        
        for category, rows in sorted(categories.items()):
            # Clean category name for filename
            safe_category = "".join(c for c in category if c.isalnum() or c in (' ', '-', '_')).strip()
            safe_category = safe_category.replace(' ', '_')
            if not safe_category:
                safe_category = 'Uncategorized'
            
            output_file = output_dir / f"{base_name}_{safe_category}.csv"
            
            print(f"\nWriting {len(rows)} rows to {output_file.name}...")
            with open(output_file, 'w', newline='', encoding='utf-8') as outfile:
                writer = csv.DictWriter(outfile, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(rows)
            
            files_created.append((category, output_file, len(rows)))
        
        print(f"\n=== Summary ===")
        print(f"Total rows processed: {row_count}")
        print(f"Categories created: {len(files_created)}")
        print(f"\nFiles created:")
        for category, filepath, count in files_created:
            print(f"  {category}: {filepath.name} ({count} rows)")
        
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
        description='Split CSV file into separate files by category'
    )
    
    parser.add_argument('input_file', help='Input CSV file path')
    parser.add_argument('-o', '--output-dir',
                       help='Output directory for split files (default: same as input file)')
    
    args = parser.parse_args()
    
    if not Path(args.input_file).exists():
        print(f"Error: File '{args.input_file}' does not exist.")
        sys.exit(1)
    
    success = split_csv_by_category(args.input_file, args.output_dir)
    
    if not success:
        sys.exit(1)


if __name__ == '__main__':
    main()

