#!/usr/bin/env python3
"""
Improved navigation category matching with better text analysis.

Improvements:
- Uses title and excerpt in addition to content
- Better keyword expansion with synonyms
- TF-IDF-like scoring
- Context-aware matching
- Better handling of compound terms
- Minimum score threshold
"""

import csv
import sys
import re
from pathlib import Path
from collections import defaultdict
import math


def load_navigation_categories(nav_file):
    """Load navigation categories from the nav CSV file."""
    categories = {}
    all_categories = []
    
    try:
        with open(nav_file, 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            rows = list(reader)
            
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
    """Normalize text for matching - more comprehensive."""
    if not text:
        return ""
    
    # Remove HTML tags
    text = re.sub(r'<[^>]+>', ' ', text)
    
    # Remove URLs
    text = re.sub(r'https?://[^\s\)]+', ' ', text)
    
    # Remove markdown links but keep text
    text = re.sub(r'\[([^\]]+)\]\([^\)]+\)', r'\1', text)
    
    # Convert to lowercase
    text = text.lower()
    
    # Remove special characters but keep spaces and hyphens
    text = re.sub(r'[^\w\s\-&]', ' ', text)
    
    # Normalize whitespace
    text = re.sub(r'\s+', ' ', text)
    
    return text.strip()


def get_category_keywords(category):
    """
    Generate comprehensive keywords for a category.
    Returns a list of keywords with weights.
    """
    cat_lower = category.lower()
    keywords = []
    
    # Primary keyword (highest weight)
    keywords.append((cat_lower, 3.0))
    
    # Handle special characters
    keywords.append((cat_lower.replace("'", "'").replace("'", "'"), 2.5))
    keywords.append((cat_lower.replace("&", "and").replace("&amp;", "and"), 2.5))
    
    # Split compound categories
    if " & " in category:
        parts = [w.strip().lower() for w in category.split(" & ")]
        keywords.extend([(p, 2.0) for p in parts])
    if " and " in cat_lower:
        parts = [w.strip() for w in cat_lower.split(" and ")]
        keywords.extend([(p, 2.0) for p in parts])
    
    # Plural/singular variations
    if cat_lower.endswith('s') and len(cat_lower) > 3:
        keywords.append((cat_lower[:-1], 1.5))  # Remove 's'
    elif not cat_lower.endswith('s') and len(cat_lower) > 3:
        keywords.append((cat_lower + 's', 1.5))  # Add 's'
        keywords.append((cat_lower + 'es', 1.5))  # Add 'es' for words ending in certain letters
    
    return keywords


def get_expanded_keywords(category):
    """
    Get expanded keywords with synonyms and related terms.
    This is a comprehensive mapping for better matching.
    """
    expansions = {
        # Meals
        'breakfast': ['breakfast', 'morning meal', 'brunch', 'pancake', 'waffle', 'cereal', 'eggs', 'bacon', 'toast', 'oatmeal', 'granola'],
        'lunch': ['lunch', 'midday meal', 'sandwich', 'wrap', 'salad'],
        'dinner': ['dinner', 'evening meal', 'supper', 'main course'],
        'appetizers': ['appetizer', 'appetiser', 'starter', 'hors d\'oeuvre', 'snack', 'finger food', 'canapé'],
        'main dishes': ['main dish', 'main course', 'entree', 'entrée', 'dinner', 'meal'],
        'side dishes': ['side dish', 'side', 'accompaniment', 'garnish'],
        'desserts': ['dessert', 'sweet', 'cake', 'pie', 'cookie', 'biscuit', 'ice cream', 'pudding', 'treat'],
        'beverages': ['beverage', 'drink', 'cocktail', 'juice', 'soda', 'coffee', 'tea', 'smoothie', 'shake'],
        'soups': ['soup', 'stew', 'chowder', 'bisque', 'broth', 'consommé'],
        'salads': ['salad', 'greens', 'lettuce', 'mixed greens', 'slaw'],
        'sandwiches': ['sandwich', 'burger', 'wrap', 'panini', 'sub', 'hoagie'],
        
        # Ingredients
        'chicken': ['chicken', 'poultry', 'hen', 'rooster', 'fowl', 'chicken breast', 'chicken thigh'],
        'beef': ['beef', 'steak', 'burger', 'ground beef', 'hamburger', 'roast beef', 'brisket'],
        'pork': ['pork', 'bacon', 'ham', 'sausage', 'pig', 'pork chop', 'pork tenderloin'],
        'fish & seafood': ['fish', 'seafood', 'salmon', 'tuna', 'shrimp', 'crab', 'lobster', 'cod', 'halibut', 'mackerel', 'sardine', 'oyster', 'mussel', 'clam'],
        'pasta': ['pasta', 'spaghetti', 'noodles', 'macaroni', 'penne', 'fettuccine', 'linguine', 'ravioli'],
        'rice': ['rice', 'risotto', 'wild rice', 'brown rice', 'white rice'],
        'vegetables': ['vegetable', 'veggie', 'veggies', 'carrot', 'broccoli', 'pepper', 'onion', 'tomato', 'potato', 'celery'],
        'cheese': ['cheese', 'cheddar', 'mozzarella', 'parmesan', 'swiss', 'brie', 'gouda', 'feta'],
        'chocolate': ['chocolate', 'cocoa', 'cacao', 'chocolate bar', 'chocolate chip'],
        'fruit': ['fruit', 'apple', 'banana', 'berry', 'berries', 'orange', 'grape', 'peach', 'pear'],
        
        # Occasions
        'thanksgiving': ['thanksgiving', 'turkey day', 'thanksgiving day', 'november'],
        'christmas': ['christmas', 'holiday', 'xmas', 'christmas day', 'december'],
        'new year\'s eve': ['new year', 'new year\'s', 'new years', 'new year\'s eve', 'december 31'],
        'valentines day': ['valentine', 'valentines', 'valentine\'s', 'valentine\'s day', 'february 14'],
        'halloween': ['halloween', 'trick or treat', 'october 31', 'all hallows eve'],
        'easter': ['easter', 'easter egg', 'easter sunday', 'spring holiday'],
        'superbowl': ['super bowl', 'superbowl', 'super bowl sunday', 'nfl championship'],
        '4th july': ['4th of july', 'july 4th', 'independence day', 'fourth of july', 'july fourth'],
        'summer': ['summer', 'summertime', 'summer season', 'june', 'july', 'august'],
        'winter': ['winter', 'wintertime', 'winter season', 'december', 'january', 'february'],
        'spring': ['spring', 'springtime', 'spring season', 'march', 'april', 'may'],
        'fall': ['fall', 'autumn', 'autumn season', 'september', 'october', 'november'],
        'passover': ['passover', 'pesach', 'seder'],
        'chinese new year': ['chinese new year', 'lunar new year', 'spring festival'],
        
        # Everyday
        '30 minutes or less': ['quick', 'fast', '30 minutes', 'under 30', 'quick recipe', 'fast recipe', 'quick meal', 'easy recipe', 'simple recipe'],
        'slow cooker': ['slow cooker', 'crock pot', 'crockpot', 'slow-cooked'],
        'one pot': ['one pot', 'one-pot', 'single pot', 'one pan', 'one-pan'],
        'casseroles': ['casserole', 'bake', 'baked dish', 'oven dish'],
        'sheet pan': ['sheet pan', 'sheet-pan', 'baking sheet', 'roasting pan'],
        
        # Diet types
        'healthy': ['healthy', 'nutritious', 'nutrient', 'wellness', 'health', 'good for you', 'wholesome'],
        'gluten free': ['gluten free', 'gluten-free', 'gluten free', 'gf', 'no gluten'],
        'dairy free': ['dairy free', 'dairy-free', 'lactose free', 'no dairy'],
        'vegetarian': ['vegetarian', 'veggie', 'meatless', 'no meat', 'plant-based'],
        'vegan': ['vegan', 'plant-based', 'no animal products'],
        'high protein': ['high protein', 'protein-rich', 'protein', 'high-protein'],
    }
    
    return expansions.get(category.lower(), [])


def calculate_tf_idf_score(term, text, all_texts):
    """Calculate a simple TF-IDF-like score for a term in text."""
    # Term frequency in this text
    tf = len(re.findall(r'\b' + re.escape(term) + r'\b', text, re.IGNORECASE))
    
    # Document frequency (how many texts contain this term)
    df = sum(1 for t in all_texts if term.lower() in t.lower())
    
    # Simple IDF (inverse document frequency)
    if df > 0:
        idf = math.log(len(all_texts) / df)
    else:
        idf = 1.0
    
    return tf * idf


def find_matching_categories_improved(content, title, excerpt, all_categories, categories_dict):
    """
    Improved category matching using multiple text fields and better algorithms.
    Returns: list of tuples (category, confidence_score)
    """
    if not content and not title and not excerpt:
        return []
    
    # Combine all text fields with weights
    # Title is most important, then excerpt, then content
    combined_text = ""
    if title:
        title_norm = normalize_text(title)
        combined_text += " " + " ".join([title_norm] * 3)  # Repeat title 3x for emphasis
    if excerpt:
        excerpt_norm = normalize_text(excerpt)
        combined_text += " " + " ".join([excerpt_norm] * 2)  # Repeat excerpt 2x
    if content:
        combined_text += " " + normalize_text(content)
    
    combined_text = normalize_text(combined_text)
    
    if not combined_text:
        return []
    
    category_scores = defaultdict(float)
    category_confidence = defaultdict(float)  # Track confidence separately
    
    # Phase 1: Direct keyword matching with weights
    for category in all_categories:
        keywords = get_category_keywords(category)
        
        for keyword, weight in keywords:
            # Exact word match (with word boundaries) - highest score
            pattern = r'\b' + re.escape(keyword) + r'\b'
            matches = len(re.findall(pattern, combined_text, re.IGNORECASE))
            if matches > 0:
                category_scores[category] += matches * weight * 2.0
            
            # Partial match (substring) - lower score
            if keyword in combined_text:
                category_scores[category] += weight * 0.5
    
    # Phase 2: Expanded keyword matching (synonyms and related terms)
    for category in all_categories:
        expanded = get_expanded_keywords(category)
        
        for keyword in expanded:
            # Exact word match
            pattern = r'\b' + re.escape(keyword) + r'\b'
            matches = len(re.findall(pattern, combined_text, re.IGNORECASE))
            if matches > 0:
                category_scores[category] += matches * 2.0
            
            # Partial match
            if keyword in combined_text:
                category_scores[category] += 1.0
    
    # Phase 3: Context-aware matching
    # Check for recipe indicators
    recipe_indicators = ['recipe', 'ingredients', 'directions', 'instructions', 'serves', 'prep time', 'cook time']
    if any(indicator in combined_text for indicator in recipe_indicators):
        # Boost meal-related categories
        for meal in ['breakfast', 'lunch', 'dinner', 'appetizers', 'main dishes', 'side dishes', 'desserts']:
            if meal in all_categories:
                category_scores[meal] += 1.5
    
    # Check for cooking method indicators
    cooking_methods = {
        'slow cooker': ['slow cook', 'crock pot', 'crockpot'],
        'one pot': ['one pot', 'one-pan', 'single pot'],
        'sheet pan': ['sheet pan', 'roasting pan', 'baking sheet'],
        '30 minutes or less': ['quick', 'fast', '30 min', 'under 30'],
    }
    
    for method, indicators in cooking_methods.items():
        if method in all_categories:
            if any(indicator in combined_text for indicator in indicators):
                category_scores[method] += 2.0
    
    # Phase 4: Boost categories that appear in title
    if title:
        title_normalized = normalize_text(title)
        for category in all_categories:
            cat_lower = category.lower()
            if cat_lower in title_normalized:
                category_scores[category] += 5.0  # Strong boost for title matches
    
    # Calculate confidence scores (0-1 scale)
    max_score = max(category_scores.values()) if category_scores else 1.0
    for cat in category_scores:
        if max_score > 0:
            category_confidence[cat] = min(category_scores[cat] / max_score, 1.0)
        else:
            category_confidence[cat] = 0.0
    
    # Get top matches with minimum score threshold
    min_score = 2.0  # Minimum score to be considered
    sorted_matches = sorted(
        [(cat, score, category_confidence.get(cat, 0.0)) for cat, score in category_scores.items() if score >= min_score],
        key=lambda x: (-x[1], -x[2], x[0])  # Sort by score, then confidence, then name
    )
    
    # Return top matches (limit to top 5, with confidence >= 0.3)
    min_confidence = 0.3
    return [cat for cat, score, conf in sorted_matches[:5] if conf >= min_confidence]


def add_navigation_column_improved(input_csv, output_csv, nav_file):
    """Add navigation column with improved matching."""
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
        
        rows = list(reader)
    
    print(f"Processing {len(rows)} rows with improved matching...")
    
    # Process each row
    for i, row in enumerate(rows):
        if (i + 1) % 100 == 0:
            print(f"  Processed {i + 1}/{len(rows)} rows...")
        
        content = row.get('content', '')
        title = row.get('title', '')
        excerpt = row.get('excerpt', '')
        
        matching_categories = find_matching_categories_improved(
            content, title, excerpt, all_categories, categories_dict
        )
        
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
    
    # Statistics
    rows_with_nav = sum(1 for row in rows if row.get('navigation', '').strip())
    print(f"Done! Added navigation column to {len(rows)} rows.")
    print(f"  Rows with navigation: {rows_with_nav} ({rows_with_nav/len(rows)*100:.1f}%)")
    
    return True


def main():
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Add navigation categories to CSV with improved matching'
    )
    
    parser.add_argument('input_csv', help='Input CSV file path')
    parser.add_argument('-n', '--nav-file', default='foodchannel_nav.csv',
                       help='Navigation categories CSV file (default: foodchannel_nav.csv)')
    parser.add_argument('-o', '--output', 
                       help='Output CSV file path (default: input_file with _improved suffix)')
    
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
        output_path = input_path.parent / f"{input_path.stem}_improved.csv"
    
    success = add_navigation_column_improved(args.input_csv, str(output_path), args.nav_file)
    
    if not success:
        sys.exit(1)


if __name__ == '__main__':
    main()

