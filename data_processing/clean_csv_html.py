#!/usr/bin/env python3
"""
Clean HTML content in WordPress CSV export files.

This script processes CSV files and cleans HTML content in post_content and post_excerpt columns,
applying the same formatting as the XML to CSV converter.
"""

import csv
import re
import sys
from pathlib import Path
from html.parser import HTMLParser
from html import unescape
from urllib.parse import urljoin, urlparse


class HTMLCleaner(HTMLParser):
    """HTML parser to convert HTML to formatted text with live links and image URLs."""
    
    def __init__(self, base_url=''):
        super().__init__()
        self.base_url = base_url
        self.result = []
        self.current_link = None
        self.current_link_text = []
        self.in_strong = False
        self.in_em = False
        self.in_code = False
        self.in_paragraph = False
        
    def handle_starttag(self, tag, attrs):
        attrs_dict = dict(attrs)
        
        if tag == 'a' and 'href' in attrs_dict:
            self.current_link = attrs_dict['href']
            # Make relative URLs absolute
            if self.current_link and not urlparse(self.current_link).netloc:
                if self.base_url:
                    self.current_link = urljoin(self.base_url, self.current_link)
        elif tag == 'img' and 'src' in attrs_dict:
            img_url = attrs_dict['src']
            # Make relative URLs absolute
            if img_url and not urlparse(img_url).netloc:
                if self.base_url:
                    img_url = urljoin(self.base_url, img_url)
            # Add image URL as plain URL (spreadsheets will make it clickable)
            # Add on new line for readability
            if self.result and not self.result[-1].endswith('\n'):
                self.result.append('\n')
            self.result.append(f'{img_url}')
            # Also add alt text if available
            if 'alt' in attrs_dict and attrs_dict['alt']:
                self.result.append(f' ({attrs_dict["alt"]})')
            self.result.append('\n')
        elif tag in ['strong', 'b']:
            self.in_strong = True
            self.result.append('**')
        elif tag in ['em', 'i']:
            self.in_em = True
            self.result.append('*')
        elif tag == 'code':
            self.in_code = True
            self.result.append('`')
        elif tag == 'p':
            if self.result and not self.result[-1].endswith('\n'):
                self.result.append('\n')
            self.in_paragraph = True
        elif tag == 'br':
            self.result.append('\n')
        elif tag in ['h1', 'h2', 'h3', 'h4', 'h5', 'h6']:
            level = int(tag[1])
            self.result.append('\n' + '#' * level + ' ')
        elif tag in ['ul', 'ol']:
            if self.result and not self.result[-1].endswith('\n'):
                self.result.append('\n')
        elif tag == 'li':
            self.result.append('\n• ')
        elif tag in ['div', 'span']:
            # Just pass through, no formatting
            pass
        elif tag == 'table':
            self.result.append('\n')
        elif tag in ['tr']:
            self.result.append('\n')
        elif tag in ['td', 'th']:
            self.result.append(' | ')
        # Ignore other tags - we'll extract text from them
        
    def handle_endtag(self, tag):
        if tag == 'a':
            if self.current_link:
                link_text = ''.join(self.current_link_text).strip()
                # Use plain URL for spreadsheet compatibility (auto-hyperlinked in Excel/Sheets)
                # Add link text in parentheses for readability
                if link_text and link_text != self.current_link:
                    self.result.append(f'{link_text} ({self.current_link})')
                else:
                    self.result.append(self.current_link)
                self.current_link = None
                self.current_link_text = []
        elif tag in ['strong', 'b']:
            if self.in_strong:
                self.result.append('**')
                self.in_strong = False
        elif tag in ['em', 'i']:
            if self.in_em:
                self.result.append('*')
                self.in_em = False
        elif tag == 'code':
            if self.in_code:
                self.result.append('`')
                self.in_code = False
        elif tag == 'p':
            self.result.append('\n')
            self.in_paragraph = False
        elif tag in ['h1', 'h2', 'h3', 'h4', 'h5', 'h6']:
            self.result.append('\n')
        elif tag in ['ul', 'ol']:
            self.result.append('\n')
            
    def handle_data(self, data):
        if self.current_link:
            self.current_link_text.append(data)
        else:
            # Clean up whitespace but preserve line breaks
            cleaned = data.replace('\r\n', '\n').replace('\r', '\n')
            # Only add if not just whitespace or if we're in a meaningful context
            if cleaned.strip() or self.in_paragraph:
                self.result.append(cleaned)
    
    def get_result(self):
        text = ''.join(self.result)
        # Clean up excessive whitespace
        text = re.sub(r'\n{3,}', '\n\n', text)
        # Preserve intentional line breaks but clean up multiple spaces
        lines = text.split('\n')
        cleaned_lines = []
        for line in lines:
            # Clean up multiple spaces but preserve single spaces
            cleaned_line = re.sub(r'[ \t]+', ' ', line.strip())
            if cleaned_line or not cleaned_lines or cleaned_lines[-1]:  # Keep empty lines between paragraphs
                cleaned_lines.append(cleaned_line)
        text = '\n'.join(cleaned_lines)
        # Remove excessive blank lines
        text = re.sub(r'\n{3,}', '\n\n', text)
        return text.strip()


def extract_first_image_url(html_text, base_url=''):
    """
    Extract the first image URL from HTML content.
    
    Args:
        html_text: HTML content to search
        base_url: Base URL for making relative URLs absolute
        
    Returns:
        First image URL found, or empty string
    """
    if not html_text:
        return ''
    
    # Unescape HTML entities
    text = unescape(str(html_text))
    
    # Find first img tag with src attribute
    img_match = re.search(r'<img[^>]+src=["\']([^"\']+)["\']', text, re.IGNORECASE)
    if img_match:
        img_url = img_match.group(1)
        # Make relative URLs absolute
        if img_url and not urlparse(img_url).netloc:
            if base_url:
                img_url = urljoin(base_url, img_url)
        return img_url
    
    return ''


def clean_html_content(html_text, base_url=''):
    """
    Clean HTML content by converting to formatted text with live links and image URLs.
    
    Args:
        html_text: HTML content to clean
        base_url: Base URL for making relative links/images absolute
        
    Returns:
        Cleaned text with markdown-style formatting
    """
    if not html_text:
        return ''
    
    # Unescape HTML entities
    text = unescape(str(html_text))
    
    # Remove script and style tags completely
    text = re.sub(r'<script[^>]*>.*?</script>', '', text, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(r'<style[^>]*>.*?</style>', '', text, flags=re.DOTALL | re.IGNORECASE)
    
    # Remove comments
    text = re.sub(r'<!--.*?-->', '', text, flags=re.DOTALL)
    
    # Parse and convert HTML
    parser = HTMLCleaner(base_url=base_url)
    parser.feed(text)
    result = parser.get_result()
    
    # Final cleanup - remove any remaining HTML tags that weren't handled
    result = re.sub(r'<[^>]+>', '', result)
    
    return result


def generate_summary(text, max_length=200):
    """
    Generate a short summary from text content.
    
    Args:
        text: Text content to summarize
        max_length: Maximum length of summary in characters
        
    Returns:
        Short summary text
    """
    if not text:
        return ''
    
    # Remove markdown formatting for summary
    text = re.sub(r'\*\*([^*]+)\*\*', r'\1', text)  # Remove bold
    text = re.sub(r'\*([^*]+)\*', r'\1', text)  # Remove italic
    text = re.sub(r'`([^`]+)`', r'\1', text)  # Remove code
    text = re.sub(r'\[([^\]]+)\]\([^\)]+\)', r'\1', text)  # Remove markdown links, keep text
    # Remove URLs and their surrounding parentheses (format: "Text (URL)")
    text = re.sub(r'\s*\(https?://[^\s\)]+\)', '', text)  # Remove URLs in parentheses
    text = re.sub(r'https?://[^\s\)]+', '', text)  # Remove any remaining URLs
    text = re.sub(r'\[Image:[^\]]+\]', '', text)  # Remove image markers
    
    # Clean up whitespace
    text = re.sub(r'\s+', ' ', text)
    text = text.strip()
    
    if len(text) <= max_length:
        return text
    
    # Try to cut at sentence boundary
    sentences = re.split(r'([.!?]\s+)', text)
    summary = ''
    for i in range(0, len(sentences), 2):
        if i + 1 < len(sentences):
            sentence = sentences[i] + sentences[i + 1]
        else:
            sentence = sentences[i]
        
        if len(summary + sentence) <= max_length:
            summary += sentence
        else:
            break
    
    # If we didn't get a good sentence break, just truncate
    if not summary or len(summary) < max_length * 0.5:
        summary = text[:max_length].rsplit(' ', 1)[0]  # Cut at word boundary
        if summary != text[:max_length]:
            summary += '...'
    else:
        # Remove trailing whitespace
        summary = summary.strip()
    
    return summary


def clean_csv_html(input_file, output_file, base_url=''):
    """
    Clean HTML content in a WordPress CSV export file.
    
    Args:
        input_file: Path to input CSV file
        output_file: Path to output CSV file
        base_url: Base URL for making relative links/images absolute
    """
    try:
        with open(input_file, 'r', encoding='utf-8', errors='ignore') as infile:
            reader = csv.DictReader(infile)
            fieldnames = list(reader.fieldnames)
            
            if not fieldnames:
                print("Error: CSV file has no headers.")
                return False
            
            # Check if required columns exist
            has_content = 'post_content' in fieldnames
            has_excerpt = 'post_excerpt' in fieldnames
            
            if not has_content:
                print("Warning: 'post_content' column not found. Nothing to clean.")
                return False
            
            # Add post_image column before post_content
            if 'post_image' not in fieldnames:
                content_index = fieldnames.index('post_content')
                fieldnames.insert(content_index, 'post_image')
            
            rows_processed = 0
            with open(output_file, 'w', newline='', encoding='utf-8') as outfile:
                # Write header manually
                outfile.write(','.join(fieldnames) + '\n')
                
                for row in reader:
                    # Extract first image URL for Google Sheets
                    if has_content and row.get('post_content'):
                        original_content = row['post_content']
                        # Extract image URL from original HTML (before cleaning)
                        img_url = extract_first_image_url(original_content, base_url)
                        if img_url:
                            # Write just the URL - Google Sheets will add apostrophe to =IMAGE() formulas
                            # User can wrap it with =IMAGE() formula in Google Sheets, or use:
                            # =IMAGE(A1) where A1 contains the URL
                            row['post_image'] = img_url
                        else:
                            row['post_image'] = ''
                        
                        # Clean post_content
                        row['post_content'] = clean_html_content(original_content, base_url)
                    else:
                        row['post_image'] = ''
                    
                    # Clean or generate post_excerpt
                    if has_excerpt:
                        excerpt = row.get('post_excerpt', '').strip()
                        if not excerpt and has_content and row.get('post_content'):
                            # Generate summary from cleaned content
                            row['post_excerpt'] = generate_summary(row['post_content'], max_length=200)
                        elif excerpt:
                            # Clean existing excerpt
                            row['post_excerpt'] = clean_html_content(excerpt, base_url)
                    
                    # Ensure all fieldnames are present in row
                    for field in fieldnames:
                        if field not in row:
                            row[field] = ''
                    
                    # Write row manually with proper CSV formatting
                    row_values = []
                    for field in fieldnames:
                        value = str(row.get(field, ''))
                        # Use CSV writer to properly quote fields that need it
                        # Check if field needs quoting (contains comma, quote, or newline)
                        if ',' in value or '"' in value or '\n' in value or '\r' in value:
                            # Escape quotes and wrap in quotes
                            value = '"' + value.replace('"', '""') + '"'
                        row_values.append(value)
                    
                    outfile.write(','.join(row_values) + '\n')
                    rows_processed += 1
                    
                    if rows_processed % 1000 == 0:
                        print(f"Processed {rows_processed} rows...")
        
        print(f"Successfully processed {rows_processed} rows from {input_file} to {output_file}")
        print("\nNote: Google Sheets may add a leading apostrophe to formulas when importing CSV.")
        print("To fix this after importing:")
        print("1. Select the post_image column")
        print("2. Use Find & Replace (Ctrl+H or Cmd+Shift+H)")
        print("3. Find: '=IMAGE")
        print("4. Replace: =IMAGE")
        print("5. Click 'Replace all'")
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
        description='Clean HTML content in WordPress CSV export files',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python clean_csv_html.py input.csv output.csv
  python clean_csv_html.py input.csv output.csv --base-url https://example.com
        """
    )
    
    parser.add_argument('input_file', help='Input CSV file path')
    parser.add_argument('output_file', help='Output CSV file path')
    parser.add_argument('--base-url', '-u',
                       default='',
                       help='Base URL for making relative links/images absolute')
    
    args = parser.parse_args()
    
    # Validate input file exists
    if not Path(args.input_file).exists():
        print(f"Error: Input file '{args.input_file}' does not exist.")
        sys.exit(1)
    
    # Clean CSV
    success = clean_csv_html(args.input_file, args.output_file, args.base_url)
    
    if not success:
        sys.exit(1)


if __name__ == '__main__':
    main()

