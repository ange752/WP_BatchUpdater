#!/usr/bin/env python3
"""
Add navigation categories to CSV based on content analysis.

Analyzes the content column and matches it to categories from foodchannel_nav.csv.
"""

import csv
import sys
import re
from pathlib import Path
from collections import defaultdict


def load_navigation_categories(nav_file):
    """
    Load navigation categories from the nav CSV file.
    
    Returns:
        dict: Dictionary mapping category names to their type/group
        list: List of all category names for matching
    """
    categories = {}
    all_categories = []
    
    try:
        with open(nav_file, 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            rows = list(reader)
            
            # Extract categories from each column
            # Column 0: Meals
            # Column 1: Ingredients
            # Column 2: Occasions
            # Column 3: Everyday
            # Column 4: Diet type
            # Column 6: Expert Advice
            
            column_types = {
                0: 'Meals',
                1: 'Ingredients',
                2: 'Occasions',
                3: 'Everyday',
                4: 'Diet type',
                6: 'Expert Advice'
            }
            
            for row in rows:
                for col_idx, category_type in column_types.items():
                    if col_idx < len(row):
                        category = row[col_idx].strip()
                        if category and category not in ['', 'Recipes', 'Meals', 'Ingredients', 'Occasions', 
                                                          'Everyday', 'Diet type', 'keep existing list', 
                                                          'Shows', 'Expert Advice', 'About Us', 'More occasions:', 
                                                          'Other occasions:']:
                            categories[category] = category_type
                            all_categories.append(category)
        
        return categories, all_categories
    except Exception as e:
        print(f"Error loading navigation file: {e}")
        return {}, []


def normalize_text(text):
    """Normalize text for matching."""
    if not text:
        return ""
    # Convert to lowercase and remove extra whitespace
    text = text.lower()
    text = re.sub(r'\s+', ' ', text)
    return text


def find_matching_categories(content, all_categories, categories_dict):
    """
    Find matching navigation categories based on content analysis.
    
    Args:
        content: Text content to analyze
        all_categories: List of all category names
        categories_dict: Dictionary mapping categories to their types
        
    Returns:
        list: List of matching category names
    """
    if not content:
        return []
    
    content_normalized = normalize_text(content)
    matches = []
    
    # Create keyword variations for better matching
    category_keywords = {}
    for cat in all_categories:
        # Use the category name itself
        keywords = [cat.lower()]
        
        # Add variations
        cat_lower = cat.lower()
        # Handle special characters
        keywords.append(cat_lower.replace("'", "'").replace("'", "'"))
        keywords.append(cat_lower.replace("&", "and").replace("&amp;", "and"))
        
        # Split compound categories
        if " & " in cat:
            keywords.extend([w.strip() for w in cat_lower.split(" & ")])
        if " and " in cat:
            keywords.extend([w.strip() for w in cat_lower.split(" and ")])
        
        # Add plural/singular variations for common words
        if cat_lower.endswith('s') and len(cat_lower) > 3:
            keywords.append(cat_lower[:-1])  # Remove 's'
        elif not cat_lower.endswith('s'):
            keywords.append(cat_lower + 's')  # Add 's'
        
        category_keywords[cat] = keywords
    
    # Score each category based on matches
    category_scores = defaultdict(int)
    
    for category, keywords in category_keywords.items():
        for keyword in keywords:
            # Exact word match (with word boundaries)
            pattern = r'\b' + re.escape(keyword) + r'\b'
            matches_found = len(re.findall(pattern, content_normalized, re.IGNORECASE))
            if matches_found > 0:
                category_scores[category] += matches_found * 2  # Exact matches score higher
            
            # Partial match (substring)
            if keyword in content_normalized:
                category_scores[category] += 1
    
    # Also check for common phrases and context
    # Check for meal types
    meal_indicators = {
        'breakfast': ['breakfast', 'morning meal', 'pancake', 'waffle', 'cereal', 'eggs', 'bacon', 'toast'],
        'lunch': ['lunch', 'midday', 'sandwich', 'wrap'],
        'dinner': ['dinner', 'evening meal', 'supper'],
        'appetizers': ['appetizer', 'starter', 'hors d\'oeuvre', 'snack'],
        'main dishes': ['main dish', 'entree', 'main course', 'dinner'],
        'side dishes': ['side dish', 'side', 'accompaniment'],
        'desserts': ['dessert', 'sweet', 'cake', 'pie', 'cookie', 'ice cream'],
        'beverages': ['beverage', 'drink', 'cocktail', 'juice', 'soda', 'coffee', 'tea'],
        'soups': ['soup', 'stew', 'chowder', 'bisque'],
        'salads': ['salad', 'greens', 'lettuce'],
        'sandwiches': ['sandwich', 'burger', 'wrap', 'panini'],
    }
    
    for meal_type, indicators in meal_indicators.items():
        if any(indicator in content_normalized for indicator in indicators):
            if meal_type in all_categories:
                category_scores[meal_type] += 3
    
    # Check for ingredients
    ingredient_indicators = {
        'chicken': ['chicken', 'poultry', 'hen'],
        'beef': ['beef', 'steak', 'burger', 'ground beef'],
        'pork': ['pork', 'bacon', 'ham', 'sausage', 'pig'],
        'fish & seafood': ['fish', 'seafood', 'salmon', 'tuna', 'shrimp', 'crab', 'lobster'],
        'pasta': ['pasta', 'spaghetti', 'noodles', 'macaroni'],
        'rice': ['rice', 'risotto'],
        'vegetables': ['vegetable', 'veggie', 'carrot', 'broccoli', 'pepper'],
        'cheese': ['cheese', 'cheddar', 'mozzarella'],
        'chocolate': ['chocolate', 'cocoa'],
        'fruit': ['fruit', 'apple', 'banana', 'berry'],
    }
    
    for ingredient, indicators in ingredient_indicators.items():
        if any(indicator in content_normalized for indicator in indicators):
            if ingredient in all_categories:
                category_scores[ingredient] += 3
    
    # Check for occasions
    occasion_indicators = {
        'thanksgiving': ['thanksgiving', 'turkey day'],
        'christmas': ['christmas', 'holiday', 'xmas'],
        'new year\'s eve': ['new year', 'new year\'s', 'new years'],
        'valentines day': ['valentine', 'valentines', 'valentine\'s'],
        'halloween': ['halloween', 'trick or treat'],
        'easter': ['easter', 'easter egg'],
        'superbowl': ['super bowl', 'superbowl', 'super bowl sunday'],
        '4th july': ['4th of july', 'july 4th', 'independence day', 'fourth of july'],
        'summer': ['summer', 'summertime'],
        'winter': ['winter', 'wintertime'],
        'spring': ['spring', 'springtime'],
        'fall': ['fall', 'autumn'],
    }
    
    for occasion, indicators in occasion_indicators.items():
        if any(indicator in content_normalized for indicator in indicators):
            if occasion in all_categories:
                category_scores[occasion] += 3
    
    # Check for everyday cooking methods
    everyday_indicators = {
        '30 minutes or less': ['quick', 'fast', '30 minutes', 'under 30', 'quick recipe'],
        'slow cooker': ['slow cooker', 'crock pot', 'crockpot'],
        'one pot': ['one pot', 'one-pot', 'single pot'],
        'casseroles': ['casserole', 'bake'],
        'sheet pan': ['sheet pan', 'sheet-pan', 'baking sheet'],
    }
    
    for method, indicators in everyday_indicators.items():
        if any(indicator in content_normalized for indicator in indicators):
            if method in all_categories:
                category_scores[method] += 3
    
    # Check for diet types
    diet_indicators = {
        'healthy': ['healthy', 'nutritious', 'nutrient', 'wellness'],
        'gluten free': ['gluten free', 'gluten-free', 'gluten free'],
        'dairy free': ['dairy free', 'dairy-free', 'lactose free'],
        'vegetarian': ['vegetarian', 'veggie', 'meatless'],
        'vegan': ['vegan', 'plant-based'],
        'high protein': ['high protein', 'protein-rich', 'protein'],
    }
    
    for diet, indicators in diet_indicators.items():
        if any(indicator in content_normalized for indicator in indicators):
            if diet in all_categories:
                category_scores[diet] += 3
    
    # Get top matches (categories with score > 0)
    # Sort by score descending, then alphabetically
    sorted_matches = sorted(
        [(cat, score) for cat, score in category_scores.items() if score > 0],
        key=lambda x: (-x[1], x[0])
    )
    
    # Return top matches (limit to top 5 to avoid too many categories)
    return [cat for cat, score in sorted_matches[:5]]


def add_navigation_column(input_csv, output_csv, nav_file):
    """
    Add navigation column to CSV file based on content analysis.
    
    Args:
        input_csv: Path to input CSV file
        output_csv: Path to output CSV file
        nav_file: Path to navigation categories CSV file
    """
    # Load navigation categories
    print(f"Loading navigation categories from {nav_file}...")
    categories_dict, all_categories = load_navigation_categories(nav_file)
    print(f"Loaded {len(all_categories)} navigation categories")
    
    # Read input CSV
    print(f"Reading {input_csv}...")
    rows = []
    fieldnames = None
    
    with open(input_csv, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        fieldnames = list(reader.fieldnames)
        
        if 'content' not in fieldnames:
            print("Error: 'content' column not found in CSV file.")
            return False
        
        rows = list(reader)
    
    print(f"Processing {len(rows)} rows...")
    
    # Process each row
    for i, row in enumerate(rows):
        if (i + 1) % 100 == 0:
            print(f"  Processed {i + 1}/{len(rows)} rows...")
        
        content = row.get('content', '')
        matching_categories = find_matching_categories(content, all_categories, categories_dict)
        
        # Join categories with semicolon for CSV
        row['navigation'] = '; '.join(matching_categories) if matching_categories else ''
    
    # Write output CSV with navigation as first column
    print(f"Writing output to {output_csv}...")
    
    # Reorder fieldnames to put navigation first
    new_fieldnames = ['navigation'] + [f for f in fieldnames if f != 'navigation']
    
    with open(output_csv, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=new_fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    
    print(f"Done! Added navigation column to {len(rows)} rows.")
    return True


def main():
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Add navigation categories to CSV based on content analysis'
    )
    
    parser.add_argument('input_csv', help='Input CSV file path')
    parser.add_argument('-n', '--nav-file', default='foodchannel_nav.csv',
                       help='Navigation categories CSV file (default: foodchannel_nav.csv)')
    parser.add_argument('-o', '--output', 
                       help='Output CSV file path (default: input_file with _with_nav suffix)')
    
    args = parser.parse_args()
    
    input_path = Path(args.input_csv)
    if not input_path.exists():
        print(f"Error: File '{args.input_csv}' does not exist.")
        sys.exit(1)
    
    nav_path = Path(args.nav_file)
    if not nav_path.exists():
        print(f"Error: Navigation file '{args.nav_file}' does not exist.")
        sys.exit(1)
    
    if args.output:
        output_path = Path(args.output)
    else:
        output_path = input_path.parent / f"{input_path.stem}_with_nav.csv"
    
    success = add_navigation_column(args.input_csv, str(output_path), args.nav_file)
    
    if not success:
        sys.exit(1)


if __name__ == '__main__':
    main()

