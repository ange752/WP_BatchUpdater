#!/usr/bin/env python3
"""
Batch update WordPress posts with automatic pauses and status reports.

Processes CSV files in batches (default: 50 files per batch).
Shows status report after each batch and waits for confirmation before continuing.
"""

import subprocess
import sys
import glob
import time
import json
from datetime import datetime
from pathlib import Path
from collections import defaultdict


def get_csv_files(pattern):
    """Get all CSV files matching the pattern, sorted."""
    files = sorted(glob.glob(pattern))
    # Exclude test files and nav file
    files = [f for f in files if not f.endswith('_nav.csv') and 'test' not in f.lower()]
    return files


def run_batch_update(site, username, app_password, files, batch_num, total_batches, 
                     delay=0.5, dry_run=False, replace=False, not_found_report=None):
    """
    Run batch update on a set of files.
    
    Returns: (success, stats_dict)
    """
    print(f"\n{'='*70}")
    print(f"BATCH {batch_num} of {total_batches}")
    print(f"{'='*70}")
    print(f"Processing {len(files)} files in this batch...")
    print()
    
    # Aggregate stats from all files in batch
    batch_stats = {
        'total_posts': 0,
        'updated': 0,
        'skipped': 0,
        'not_found': 0,
        'errors': 0
    }
    
    success_count = 0
    error_count = 0
    
    # Process each file individually
    for file_idx, file_path in enumerate(files, 1):
        print(f"  [{file_idx}/{len(files)}] Processing: {Path(file_path).name}")
        
        # Build command for single file
        cmd = [
            sys.executable,
            'batch_update_wordpress_posts.py',
            '--site', site,
            '--username', username,
            '--app-password', app_password,
            '--file', file_path,
            '--delay', str(delay)
        ]
        
        if dry_run:
            cmd.append('--dry-run')
        
        if replace:
            cmd.append('--replace')
        
        if not_found_report:
            # Append batch and file number to report name
            file_num = (batch_num - 1) * len(files) + file_idx
            cmd.extend(['--not-found-report', f'{not_found_report}_batch{batch_num}_file{file_num}.csv'])
        
        # Run the update script for this file
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=1800  # 30 minute timeout per file
            )
            
            # Parse output for statistics
            output = result.stdout + result.stderr
            
            # Show last few lines if there are errors
            if result.returncode != 0:
                print(f"    ⚠️  File completed with errors")
                error_lines = output.split('\n')[-5:]
                for line in error_lines:
                    if line.strip():
                        print(f"      {line}")
                error_count += 1
            else:
                print(f"    ✓ File completed successfully")
                success_count += 1
            
            # Parse and aggregate stats
            file_stats = parse_statistics(output)
            for key in batch_stats:
                batch_stats[key] += file_stats.get(key, 0)
        
        except subprocess.TimeoutExpired:
            print(f"    ✗ File timed out after 30 minutes")
            error_count += 1
        except Exception as e:
            print(f"    ✗ Error processing file: {e}")
            error_count += 1
    
    print(f"\n  Batch {batch_num} summary: {success_count} successful, {error_count} errors")
    
    return error_count == 0, batch_stats


def parse_statistics(output):
    """Parse statistics from script output."""
    stats = {
        'total_posts': 0,
        'updated': 0,
        'skipped': 0,
        'not_found': 0,
        'errors': 0
    }
    
    lines = output.split('\n')
    for line in lines:
        if 'Total posts processed:' in line:
            try:
                stats['total_posts'] = int(line.split(':')[1].strip().replace(',', ''))
            except:
                pass
        elif 'Successfully updated:' in line:
            try:
                stats['updated'] = int(line.split(':')[1].strip().replace(',', ''))
            except:
                pass
        elif 'Skipped:' in line:
            try:
                stats['skipped'] = int(line.split(':')[1].strip().replace(',', ''))
            except:
                pass
        elif 'Not found in WordPress:' in line:
            try:
                stats['not_found'] = int(line.split(':')[1].strip().replace(',', ''))
            except:
                pass
        elif 'Errors:' in line:
            try:
                stats['errors'] = int(line.split(':')[1].strip().replace(',', ''))
            except:
                pass
    
    return stats


def print_batch_summary(batch_num, stats, cumulative_stats):
    """Print summary for current batch and cumulative totals."""
    print(f"\n{'='*70}")
    print(f"BATCH {batch_num} SUMMARY")
    print(f"{'='*70}")
    print(f"Posts processed this batch: {stats.get('total_posts', 0):,}")
    print(f"Successfully updated: {stats.get('updated', 0):,}")
    print(f"Skipped: {stats.get('skipped', 0):,}")
    print(f"  - Not found: {stats.get('not_found', 0):,}")
    print(f"Errors: {stats.get('errors', 0):,}")
    
    print(f"\n{'='*70}")
    print(f"CUMULATIVE TOTALS (All batches so far)")
    print(f"{'='*70}")
    print(f"Total posts processed: {cumulative_stats['total_posts']:,}")
    print(f"Successfully updated: {cumulative_stats['updated']:,}")
    print(f"Skipped: {cumulative_stats['skipped']:,}")
    print(f"  - Not found: {cumulative_stats['not_found']:,}")
    print(f"Errors: {cumulative_stats['errors']:,}")
    
    if cumulative_stats['total_posts'] > 0:
        success_rate = (cumulative_stats['updated'] / cumulative_stats['total_posts']) * 100
        print(f"\nSuccess rate: {success_rate:.1f}%")
    
    print(f"{'='*70}\n")


def main():
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Batch update WordPress posts with automatic pauses',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Process all CSV files in batches of 50
  python batch_update_with_pauses.py \
    --site https://yoursite.com \
    --username admin \
    --app-password your_password \
    --file-pattern "csv_from_excel/foodchannel_*.csv" \
    --batch-size 50
  
  # Dry run with smaller batches
  python batch_update_with_pauses.py \
    --site https://yoursite.com \
    --username admin \
    --app-password your_password \
    --file-pattern "csv_from_excel/foodchannel_*.csv" \
    --batch-size 10 \
    --dry-run
        """
    )
    
    parser.add_argument('--site', required=True,
                       help='WordPress site URL')
    parser.add_argument('--username', required=True,
                       help='WordPress username')
    parser.add_argument('--app-password', required=True,
                       help='WordPress Application Password')
    parser.add_argument('--file-pattern', required=True,
                       help='CSV file pattern (e.g., "csv_from_excel/foodchannel_*.csv")')
    parser.add_argument('--batch-size', type=int, default=50,
                       help='Number of files per batch (default: 50)')
    parser.add_argument('--delay', type=float, default=0.5,
                       help='Delay between requests (default: 0.5)')
    parser.add_argument('--dry-run', action='store_true',
                       help='Test mode - don\'t actually update')
    parser.add_argument('--replace', action='store_true',
                       help='Replace all categories (instead of adding)')
    parser.add_argument('--not-found-report', 
                       help='Base name for not-found reports (e.g., "not_found")')
    parser.add_argument('--auto-continue', action='store_true',
                       help='Auto-continue without prompting (for unattended runs)')
    
    args = parser.parse_args()
    
    # Get all CSV files
    print("Finding CSV files...")
    all_files = get_csv_files(args.file_pattern)
    
    if not all_files:
        print(f"✗ No CSV files found matching: {args.file_pattern}")
        sys.exit(1)
    
    total_files = len(all_files)
    batch_size = args.batch_size
    total_batches = (total_files + batch_size - 1) // batch_size  # Ceiling division
    
    print(f"\n{'='*70}")
    print(f"BATCH PROCESSING SETUP")
    print(f"{'='*70}")
    print(f"Total CSV files found: {total_files}")
    print(f"Batch size: {batch_size} files per batch")
    print(f"Total batches: {total_batches}")
    print(f"Mode: {'DRY RUN' if args.dry_run else 'LIVE UPDATE'}")
    print(f"Auto-continue: {'Yes' if args.auto_continue else 'No (will pause after each batch)'}")
    print(f"{'='*70}\n")
    
    if not args.auto_continue:
        response = input("Press Enter to start, or Ctrl+C to cancel... ")
        print()
    
    # Record start time
    start_time = time.time()
    
    # Cumulative statistics
    cumulative_stats = {
        'total_posts': 0,
        'updated': 0,
        'skipped': 0,
        'not_found': 0,
        'errors': 0
    }
    
    # Process in batches
    for batch_num in range(1, total_batches + 1):
        start_idx = (batch_num - 1) * batch_size
        end_idx = min(start_idx + batch_size, total_files)
        batch_files = all_files[start_idx:end_idx]
        
        print(f"\n📦 Batch {batch_num}/{total_batches}")
        print(f"   Files {start_idx + 1}-{end_idx} of {total_files}")
        print(f"   Files in this batch: {len(batch_files)}")
        
        # Run batch
        success, stats = run_batch_update(
            args.site,
            args.username,
            args.app_password,
            batch_files,
            batch_num,
            total_batches,
            delay=args.delay,
            dry_run=args.dry_run,
            replace=args.replace,
            not_found_report=args.not_found_report
        )
        
        # Update cumulative stats
        for key in cumulative_stats:
            cumulative_stats[key] += stats.get(key, 0)
        
        # Print summary
        print_batch_summary(batch_num, stats, cumulative_stats)
        
        # Pause before next batch (unless last batch or auto-continue)
        if batch_num < total_batches:
            if args.auto_continue:
                print(f"⏳ Continuing to batch {batch_num + 1}...")
                # No delay - continuous processing
            else:
                print(f"⏸️  Paused after batch {batch_num}")
                print(f"   Ready to process batch {batch_num + 1} of {total_batches}")
                print()
                response = input("Press Enter to continue to next batch, or 'q' to quit: ")
                if response.lower() == 'q':
                    print("\n⚠️  Processing stopped by user")
                    print("Cumulative statistics so far:")
                    print_batch_summary(batch_num, stats, cumulative_stats)
                    sys.exit(0)
                print()
    
    # Calculate final timing
    end_time = time.time()
    total_elapsed = end_time - start_time if 'start_time' in locals() else 0
    total_hours = total_elapsed / 3600
    total_minutes = (total_elapsed % 3600) / 60
    
    # Final summary
    print(f"\n{'='*70}")
    print(f"🎉 ALL BATCHES COMPLETE!")
    print(f"{'='*70}")
    print(f"Total files processed: {total_files}")
    print(f"Total batches: {total_batches}")
    if total_elapsed > 0:
        print(f"Total time elapsed: {int(total_hours)}h {int(total_minutes)}m ({total_elapsed/3600:.2f} hours)")
    print()
    print("FINAL STATISTICS:")
    print(f"  Total posts processed: {cumulative_stats['total_posts']:,}")
    print(f"  Successfully updated: {cumulative_stats['updated']:,}")
    print(f"  Skipped: {cumulative_stats['skipped']:,}")
    print(f"    - Not found: {cumulative_stats['not_found']:,}")
    print(f"  Errors: {cumulative_stats['errors']:,}")
    
    if cumulative_stats['total_posts'] > 0:
        success_rate = (cumulative_stats['updated'] / cumulative_stats['total_posts']) * 100
        print(f"\n  Overall success rate: {success_rate:.1f}%")
    
    print(f"{'='*70}\n")
    
    # Save final report to file
    report_filename = f"final_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    if args.dry_run:
        report_filename = f"final_report_DRYRUN_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    
    try:
        with open(report_filename, 'w', encoding='utf-8') as f:
            f.write("=" * 70 + "\n")
            f.write("WORDPRESS BATCH UPDATE - FINAL REPORT\n")
            f.write("=" * 70 + "\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Site: {args.site}\n")
            f.write(f"Username: {args.username}\n")
            f.write(f"Mode: {'DRY RUN' if args.dry_run else 'LIVE UPDATE'}\n")
            f.write(f"File pattern: {args.file_pattern}\n")
            f.write(f"Batch size: {args.batch_size}\n")
            f.write("\n" + "=" * 70 + "\n")
            f.write("SUMMARY\n")
            f.write("=" * 70 + "\n")
            f.write(f"Total files processed: {total_files}\n")
            f.write(f"Total batches: {total_batches}\n")
            if total_elapsed > 0:
                f.write(f"Total time elapsed: {int(total_hours)}h {int(total_minutes)}m ({total_elapsed/3600:.2f} hours)\n")
            f.write("\n" + "=" * 70 + "\n")
            f.write("STATISTICS\n")
            f.write("=" * 70 + "\n")
            f.write(f"Total posts processed: {cumulative_stats['total_posts']:,}\n")
            f.write(f"Successfully updated: {cumulative_stats['updated']:,}\n")
            f.write(f"Skipped: {cumulative_stats['skipped']:,}\n")
            f.write(f"  - Not found in WordPress: {cumulative_stats['not_found']:,}\n")
            f.write(f"  - Other (no navigation, etc.): {cumulative_stats['skipped'] - cumulative_stats['not_found']:,}\n")
            f.write(f"Errors: {cumulative_stats['errors']:,}\n")
            
            if cumulative_stats['total_posts'] > 0:
                success_rate = (cumulative_stats['updated'] / cumulative_stats['total_posts']) * 100
                f.write(f"\nSuccess rate: {success_rate:.1f}%\n")
            
            f.write("\n" + "=" * 70 + "\n")
            f.write("BATCH BREAKDOWN\n")
            f.write("=" * 70 + "\n")
            # Note: Individual batch stats would need to be tracked separately
            f.write(f"Processed {total_batches} batches of up to {args.batch_size} files each\n")
            
            if args.dry_run:
                f.write("\n" + "=" * 70 + "\n")
                f.write("⚠️  THIS WAS A DRY RUN - NO POSTS WERE ACTUALLY UPDATED\n")
                f.write("=" * 70 + "\n")
        
        print(f"📄 Final report saved to: {report_filename}\n")
    except Exception as e:
        print(f"⚠️  Could not save final report: {e}\n")
    
    if args.dry_run:
        print("⚠️  This was a DRY RUN - no posts were actually updated")
        print("Remove --dry-run flag to perform actual updates\n")


if __name__ == '__main__':
    main()

