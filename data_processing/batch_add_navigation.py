#!/usr/bin/env python3
"""
Batch process all CSV files to add navigation categories.
"""

import subprocess
import sys
from pathlib import Path
import glob

def main():
    nav_file = 'foodchannel_nav.csv'
    script_file = 'add_navigation_categories.py'
    
    # Get all foodchannel_*.csv files
    csv_files = sorted(glob.glob('foodchannel_*.csv'))
    
    # Exclude the one we already processed (or process all)
    total = len(csv_files)
    print(f"Found {total} CSV files to process")
    print(f"Navigation file: {nav_file}")
    print(f"Script: {script_file}\n")
    
    processed = 0
    errors = []
    
    for i, csv_file in enumerate(csv_files, 1):
        print(f"[{i}/{total}] Processing {csv_file}...")
        
        # Create output filename
        csv_path = Path(csv_file)
        output_file = csv_path.parent / f"{csv_path.stem}_with_nav.csv"
        
        try:
            # Run the script
            result = subprocess.run(
                [sys.executable, script_file, csv_file, '-n', nav_file, '-o', str(output_file)],
                capture_output=True,
                text=True,
                timeout=300  # 5 minute timeout per file
            )
            
            if result.returncode == 0:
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
                print(f"  ✗ Error: {result.stderr}")
        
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
    
    if errors:
        print("\nErrors:")
        for error in errors:
            print(f"  - {error}")

if __name__ == '__main__':
    main()

