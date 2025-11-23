#!/usr/bin/env python3
"""
Create a comparison report showing before/after navigation category matching.
"""

import csv
import sys
from pathlib import Path
from collections import defaultdict

def analyze_file(csv_file, label):
    """Analyze a CSV file and return statistics."""
    stats = {
        'total_rows': 0,
        'rows_with_nav': 0,
        'avg_categories_per_row': 0,
        'category_counts': defaultdict(int),
        'sample_rows': []
    }
    
    try:
        with open(csv_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            rows = list(reader)
            
            stats['total_rows'] = len(rows)
            total_categories = 0
            
            for i, row in enumerate(rows):
                nav = row.get('navigation', '').strip()
                if nav:
                    stats['rows_with_nav'] += 1
                    categories = [c.strip() for c in nav.split(';') if c.strip()]
                    total_categories += len(categories)
                    
                    for cat in categories:
                        stats['category_counts'][cat] += 1
                    
                    # Collect sample rows
                    if i < 10 and nav:
                        stats['sample_rows'].append({
                            'title': row.get('title', '')[:60],
                            'navigation': nav[:100]
                        })
            
            if stats['rows_with_nav'] > 0:
                stats['avg_categories_per_row'] = total_categories / stats['rows_with_nav']
    
    except Exception as e:
        print(f"Error analyzing {csv_file}: {e}")
    
    return stats

def create_comparison_report(original_file, improved_file, output_file):
    """Create a detailed comparison report."""
    
    print("Analyzing files...")
    orig_stats = analyze_file(original_file, "Original")
    imp_stats = analyze_file(improved_file, "Improved")
    
    # Generate report
    report = []
    report.append("=" * 80)
    report.append("NAVIGATION CATEGORY MATCHING - COMPARISON REPORT")
    report.append("=" * 80)
    report.append("")
    
    # Overall statistics
    report.append("OVERALL STATISTICS")
    report.append("-" * 80)
    report.append(f"{'Metric':<40} {'Original':<20} {'Improved':<20}")
    report.append("-" * 80)
    
    orig_pct = (orig_stats['rows_with_nav'] / orig_stats['total_rows'] * 100) if orig_stats['total_rows'] > 0 else 0
    imp_pct = (imp_stats['rows_with_nav'] / imp_stats['total_rows'] * 100) if imp_stats['total_rows'] > 0 else 0
    
    report.append(f"{'Total rows':<40} {orig_stats['total_rows']:<20} {imp_stats['total_rows']:<20}")
    report.append(f"{'Rows with navigation':<40} {orig_stats['rows_with_nav']:<20} {imp_stats['rows_with_nav']:<20}")
    report.append(f"{'Match rate':<40} {orig_pct:.1f}%{'':<15} {imp_pct:.1f}%{'':<15}")
    report.append(f"{'Average categories per row':<40} {orig_stats['avg_categories_per_row']:.2f}{'':<15} {imp_stats['avg_categories_per_row']:.2f}{'':<15}")
    
    improvement = imp_stats['rows_with_nav'] - orig_stats['rows_with_nav']
    report.append(f"{'Improvement (additional matches)':<40} {'':<20} +{improvement}")
    report.append("")
    
    # Top categories
    report.append("TOP 10 CATEGORIES (by frequency)")
    report.append("-" * 80)
    report.append(f"{'Category':<40} {'Original':<20} {'Improved':<20}")
    report.append("-" * 80)
    
    all_cats = set(list(orig_stats['category_counts'].keys()) + list(imp_stats['category_counts'].keys()))
    sorted_cats = sorted(all_cats, key=lambda x: imp_stats['category_counts'][x], reverse=True)[:10]
    
    for cat in sorted_cats:
        orig_count = orig_stats['category_counts'].get(cat, 0)
        imp_count = imp_stats['category_counts'].get(cat, 0)
        report.append(f"{cat[:38]:<40} {orig_count:<20} {imp_count:<20}")
    
    report.append("")
    
    # Sample rows comparison
    report.append("SAMPLE ROWS - BEFORE AND AFTER")
    report.append("-" * 80)
    
    # Try to match rows by title for comparison
    orig_rows_by_title = {}
    imp_rows_by_title = {}
    
    try:
        with open(original_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                title = row.get('title', '').strip()
                if title:
                    orig_rows_by_title[title[:60]] = row.get('navigation', '').strip()
        
        with open(improved_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                title = row.get('title', '').strip()
                if title:
                    imp_rows_by_title[title[:60]] = row.get('navigation', '').strip()
        
        # Find examples where improved version found matches
        improved_examples = []
        for title, imp_nav in imp_rows_by_title.items():
            orig_nav = orig_rows_by_title.get(title, '')
            if imp_nav and not orig_nav:
                improved_examples.append((title, orig_nav, imp_nav))
            elif imp_nav and orig_nav and imp_nav != orig_nav:
                improved_examples.append((title, orig_nav, imp_nav))
        
        for i, (title, orig_nav, imp_nav) in enumerate(improved_examples[:10], 1):
            report.append(f"\nExample {i}:")
            report.append(f"  Title: {title}")
            report.append(f"  Original: {orig_nav if orig_nav else '(empty)'}")
            report.append(f"  Improved: {imp_nav}")
    
    except Exception as e:
        report.append(f"Error creating sample comparison: {e}")
    
    report.append("")
    report.append("=" * 80)
    
    # Write report
    report_text = "\n".join(report)
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(report_text)
    
    print(f"\nReport saved to: {output_file}")
    print("\n" + report_text)

def main():
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Create comparison report for navigation category matching'
    )
    
    parser.add_argument('original_file', help='Original CSV file (with old matching)')
    parser.add_argument('improved_file', help='Improved CSV file (with new matching)')
    parser.add_argument('-o', '--output', default='navigation_comparison_report.txt',
                       help='Output report file (default: navigation_comparison_report.txt)')
    
    args = parser.parse_args()
    
    if not Path(args.original_file).exists():
        print(f"Error: File '{args.original_file}' does not exist.")
        sys.exit(1)
    
    if not Path(args.improved_file).exists():
        print(f"Error: File '{args.improved_file}' does not exist.")
        sys.exit(1)
    
    create_comparison_report(args.original_file, args.improved_file, args.output)

if __name__ == '__main__':
    main()

