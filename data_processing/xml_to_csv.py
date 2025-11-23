#!/usr/bin/env python3
"""
XML to CSV Converter

This script converts XML files to CSV format.
It handles nested XML structures and converts them to flat CSV rows.
"""

import xml.etree.ElementTree as ET
import csv
import sys
import argparse
import re
from pathlib import Path
from html.parser import HTMLParser
from html import unescape
from urllib.parse import urljoin, urlparse


def clean_column_name(name):
    """
    Clean up column names by removing namespace prefixes and making them readable.
    
    Args:
        name: Column name to clean
        
    Returns:
        Cleaned column name
    """
    original_name = name
    
    # WordPress-specific namespace mappings
    namespace_map = {
        '{http://purl.org/dc/elements/1.1/}': 'dc_',
        '{http://purl.org/rss/1.0/modules/content/}': 'content_',
        '{http://wordpress.org/export/1.2/excerpt/}': 'excerpt_',
        '{http://wordpress.org/export/1.2/}': 'wp_',
    }
    
    # Replace known namespaces with readable prefixes
    for ns, prefix in namespace_map.items():
        if name.startswith(ns):
            name = prefix + name[len(ns):]
            break
    
    # Remove any remaining namespace prefixes like {http://...}
    name = re.sub(r'\{[^}]+\}', '', name)
    
    # Clean up any remaining braces or special characters
    name = re.sub(r'[{}]', '', name)
    
    # Remove leading/trailing underscores and normalize
    name = name.strip('_').replace('__', '_')
    
    # Handle WordPress-specific field name mappings
    wp_field_map = {
        'wp_post_id': 'post_id',
        'wp_post_type': 'post_type',
        'wp_post_name': 'post_slug',
        'wp_post_date': 'post_date',
        'wp_post_date_gmt': 'post_date_gmt',
        'wp_post_modified': 'post_modified',
        'wp_post_modified_gmt': 'post_modified_gmt',
        'wp_post_parent': 'post_parent',
        'wp_status': 'post_status',
        'wp_comment_status': 'comment_status',
        'wp_ping_status': 'ping_status',
        'wp_is_sticky': 'is_sticky',
        'wp_menu_order': 'menu_order',
        'wp_attachment_url': 'attachment_url',
        'content_encoded': 'content',
        'excerpt_encoded': 'excerpt',
        'dc_creator': 'author',
        'wp_postmeta_wp_meta_key': 'meta_key',
        'wp_postmeta_wp_meta_value': 'meta_value',
    }
    
    return wp_field_map.get(name, name)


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
    text = re.sub(r'https?://[^\s\)]+', '', text)  # Remove URLs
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


def flatten_xml(element, parent_key='', separator='_'):
    """
    Flatten an XML element into a dictionary.
    
    Args:
        element: XML element to flatten
        parent_key: Key prefix for nested elements
        separator: Separator for nested keys
        
    Returns:
        Dictionary with flattened key-value pairs
    """
    items = []
    
    # Add element text if it exists and has no children
    if element.text and element.text.strip():
        key = parent_key if parent_key else element.tag
        items.append((key, element.text.strip()))
    
    # Add attributes
    for attr_key, attr_value in element.attrib.items():
        key = f"{parent_key}{separator}{attr_key}" if parent_key else f"{element.tag}{separator}{attr_key}"
        items.append((key, attr_value))
    
    # Process child elements
    for child in element:
        child_key = f"{parent_key}{separator}{child.tag}" if parent_key else child.tag
        items.extend(flatten_xml(child, child_key, separator).items())
    
    return dict(items)


def xml_to_csv(xml_file, csv_file, root_tag=None, separator='_', truncate_content_length=None):
    """
    Convert XML file to CSV file.
    
    Args:
        xml_file: Path to input XML file
        csv_file: Path to output CSV file
        root_tag: Optional root tag to process (if None, uses root)
        separator: Separator for nested keys
        truncate_content_length: Deprecated - kept for compatibility but not used
    """
    try:
        # Parse XML file
        tree = ET.parse(xml_file)
        root = tree.getroot()
        
        # Extract base URL from WordPress export (for making relative URLs absolute)
        base_url = ''
        try:
            # Try to find wp:base_blog_url
            for elem in root.iter():
                if 'base_blog_url' in elem.tag or 'base_site_url' in elem.tag:
                    base_url = elem.text or ''
                    break
            # Fallback to link in channel
            if not base_url:
                link_elem = root.find('.//link')
                if link_elem is not None:
                    base_url = link_elem.text or ''
        except:
            pass
        
        # Determine which elements to process
        if root_tag:
            elements = root.findall(f'.//{root_tag}')
            if not elements:
                print(f"Warning: No elements found with tag '{root_tag}'. Using root element.")
                elements = [root]
        else:
            # If root has children, process each child; otherwise process root
            if len(root) > 0:
                elements = list(root)
            else:
                elements = [root]
        
        if not elements:
            print("Error: No elements found to convert.")
            return False
        
        # Flatten all elements
        flattened_data = []
        all_keys = set()
        
        for element in elements:
            flattened = flatten_xml(element, separator=separator)
            flattened_data.append(flattened)
            all_keys.update(flattened.keys())
        
        # Clean column names and create mapping
        original_to_clean = {}
        for key in all_keys:
            clean_key = clean_column_name(key)
            original_to_clean[key] = clean_key
        
        # Get unique cleaned keys
        clean_keys = sorted(set(original_to_clean.values()))
        
        # Add post_image column before content
        if 'post_image' not in clean_keys:
            if 'content' in clean_keys:
                content_index = clean_keys.index('content')
                clean_keys.insert(content_index, 'post_image')
            else:
                clean_keys.append('post_image')
        
        # Write to CSV
        with open(csv_file, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=clean_keys)
            writer.writeheader()
            
            for row in flattened_data:
                # Map original keys to cleaned keys and process values
                clean_row = {}
                content_value = None
                original_content_html = None
                
                # First pass: find original content HTML before processing
                for orig_key, value in row.items():
                    clean_key = original_to_clean[orig_key]
                    if clean_key == 'content':
                        original_content_html = str(value) if value else ''
                        break
                
                # Extract first image URL from original HTML content (before cleaning)
                if 'post_image' in clean_keys:
                    if original_content_html:
                        img_url = extract_first_image_url(original_content_html, base_url)
                        clean_row['post_image'] = img_url
                    else:
                        clean_row['post_image'] = ''
                
                # Second pass: process all values
                for orig_key, value in row.items():
                    clean_key = original_to_clean[orig_key]
                    
                    # Process HTML content fields
                    if clean_key in ['content', 'excerpt']:
                        value = clean_html_content(str(value) if value else '', base_url)
                        # Store content for later use in summary generation
                        if clean_key == 'content':
                            content_value = value
                    else:
                        value = str(value) if value else ''
                    
                    # Handle multiple values for same key (e.g., multiple categories)
                    if clean_key in clean_row:
                        # If key already exists, combine values
                        if clean_row[clean_key]:
                            clean_row[clean_key] = f"{clean_row[clean_key]}; {value}"
                        else:
                            clean_row[clean_key] = value
                    else:
                        clean_row[clean_key] = value
                
                # Generate summary for excerpt if it's empty and content exists
                if 'excerpt' in clean_keys:
                    excerpt_value = clean_row.get('excerpt', '').strip()
                    if not excerpt_value:
                        # Use content to generate summary
                        if content_value:
                            clean_row['excerpt'] = generate_summary(content_value, max_length=200)
                        # If no content either, leave excerpt empty
                
                # Fill missing keys with empty strings
                complete_row = {key: clean_row.get(key, '') for key in clean_keys}
                writer.writerow(complete_row)
        
        print(f"Successfully converted {len(flattened_data)} rows from {xml_file} to {csv_file}")
        return True
        
    except ET.ParseError as e:
        print(f"Error parsing XML file: {e}")
        return False
    except FileNotFoundError:
        print(f"Error: File '{xml_file}' not found.")
        return False
    except Exception as e:
        print(f"Error: {e}")
        return False


def main():
    parser = argparse.ArgumentParser(
        description='Convert XML files to CSV format',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python xml_to_csv.py input.xml output.csv
  python xml_to_csv.py input.xml output.csv --root-tag item
  python xml_to_csv.py input.xml output.csv --separator .
        """
    )
    
    parser.add_argument('xml_file', help='Input XML file path')
    parser.add_argument('csv_file', help='Output CSV file path')
    parser.add_argument('--root-tag', '-r', 
                       help='Root tag to process (processes all elements with this tag)')
    parser.add_argument('--separator', '-s', 
                       default='_',
                       help='Separator for nested keys (default: _)')
    parser.add_argument('--truncate-content', '-t',
                       type=int,
                       default=None,
                       help='Truncate content/excerpt fields to this length (default: no truncation)')
    
    args = parser.parse_args()
    
    # Validate input file exists
    if not Path(args.xml_file).exists():
        print(f"Error: XML file '{args.xml_file}' does not exist.")
        sys.exit(1)
    
    # Convert XML to CSV
    success = xml_to_csv(args.xml_file, args.csv_file, args.root_tag, args.separator, args.truncate_content)
    
    if not success:
        sys.exit(1)


if __name__ == '__main__':
    main()

