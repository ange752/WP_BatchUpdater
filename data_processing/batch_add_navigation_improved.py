#!/usr/bin/env python3
"""
Batch process all CSV files to add navigation categories using improved matching.
"""

import subprocess
import sys
from pathlib import Path
import glob

def main():
    nav_file = 'foodchannel_nav.csv'
    script_file = 'add_navigation_categories_improved.py'
    
    # Get all foodchannel_*.csv files
    csv_files = sorted(glob.glob('foodchannel_*.csv'))
    
    # Exclude the nav file and test files
    csv_files = [f for f in csv_files if not f.endswith('_nav.csv') and not 'test' in f.lower() and not 'improved' in f.lower()]
    
    total = len(csv_files)
    print(f"Found {total} CSV files to process")
    print(f"Navigation file: {nav_file}")
    print(f"Script: {script_file}")
    print(f"Using IMPROVED matching algorithm\n")
    
    processed = 0
    errors = []
    stats = {
        'total_rows': 0,
        'rows_with_nav': 0,
        'files_with_100pct': 0
    }
    
    for i, csv_file in enumerate(csv_files, 1):
        print(f"[{i}/{total}] Processing {csv_file}...")
        
        # Create output filename
        csv_path = Path(csv_file)
        output_file = csv_path.parent / f"{csv_path.stem}_temp_improved.csv"
        
        try:
            # Run the improved script
            result = subprocess.run(
                [sys.executable, script_file, csv_file, '-n', nav_file, '-o', str(output_file)],
                capture_output=True,
                text=True,
                timeout=300  # 5 minute timeout per file
            )
            
            if result.returncode == 0:
                # Check stats from output
                output_lines = result.stdout.split('\n')
                for line in output_lines:
                    if 'Rows with navigation:' in line:
                        try:
                            parts = line.split(':')[1].strip().split('/')
                            if len(parts) == 2:
                                with_nav = int(parts[0].strip())
                                total_rows = int(parts[1].split()[0].strip())
                                stats['rows_with_nav'] += with_nav
                                stats['total_rows'] += total_rows
                                if with_nav == total_rows:
                                    stats['files_with_100pct'] += 1
                        except:
                            pass
                
                # Replace original with new file
                output_path = Path(output_file)
                if output_path.exists():
                    output_path.replace(csv_path)
                    processed += 1
                    print(f"  ✓ Successfully processed {csv_file}")
                else:
                    errors.append(f"{csv_file}: Output file not created")
                    print(f"  ✗ Error: Output file not created")
            else:
                errors.append(f"{csv_file}: {result.stderr}")
                print(f"  ✗ Error: {result.stderr[:200]}")
        
        except subprocess.TimeoutExpired:
            errors.append(f"{csv_file}: Timeout")
            print(f"  ✗ Timeout processing {csv_file}")
        except Exception as e:
            errors.append(f"{csv_file}: {str(e)}")
            print(f"  ✗ Exception: {str(e)}")
        
        print()
    
    print("=" * 60)
    print(f"Summary:")
    print(f"  Total files: {total}")
    print(f"  Successfully processed: {processed}")
    print(f"  Errors: {len(errors)}")
    if stats['total_rows'] > 0:
        pct = (stats['rows_with_nav'] / stats['total_rows']) * 100
        print(f"  Total rows processed: {stats['total_rows']:,}")
        print(f"  Rows with navigation: {stats['rows_with_nav']:,} ({pct:.1f}%)")
        print(f"  Files with 100% match: {stats['files_with_100pct']}")
    
    if errors:
        print("\nErrors:")
        for error in errors[:10]:  # Show first 10 errors
            print(f"  - {error}")
        if len(errors) > 10:
            print(f"  ... and {len(errors) - 10} more errors")

if __name__ == '__main__':
    main()

