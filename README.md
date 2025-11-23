# XML to CSV Converter

A Python script to convert XML files to CSV format.

## Features

- Converts XML elements to CSV rows
- Handles nested XML structures
- Preserves attributes
- Flattens hierarchical data
- Command-line interface

## Requirements

- Python 3.6 or higher
- Standard library only (no external dependencies)

## Usage

### Basic Usage

```bash
python xml_to_csv.py input.xml output.csv
```

### With Root Tag

If your XML has a specific repeating element, you can specify it:

```bash
python xml_to_csv.py input.xml output.csv --root-tag item
```

### Custom Separator

Change the separator for nested keys (default is underscore):

```bash
python xml_to_csv.py input.xml output.csv --separator .
```

## Examples

### Example XML (data.xml)

```xml
<?xml version="1.0"?>
<root>
    <item>
        <name>John Doe</name>
        <age>30</age>
        <email>john@example.com</email>
    </item>
    <item>
        <name>Jane Smith</name>
        <age>25</age>
        <email>jane@example.com</email>
    </item>
</root>
```

### Convert with root tag

```bash
python xml_to_csv.py data.xml output.csv --root-tag item
```

### Resulting CSV

```csv
age,email,name
30,john@example.com,John Doe
25,jane@example.com,Jane Smith
```

## How It Works

1. Parses the XML file using ElementTree
2. Flattens each XML element into a dictionary
3. Combines all dictionaries into a CSV file
4. Nested elements are represented with separator characters (e.g., `parent_child`)

## Command-Line Options

- `xml_file`: Input XML file path (required)
- `csv_file`: Output CSV file path (required)
- `--root-tag`, `-r`: Process all elements with this tag name
- `--separator`, `-s`: Separator for nested keys (default: `_`)

