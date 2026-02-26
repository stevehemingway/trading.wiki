#!/usr/bin/env python3
"""
Scan trading wiki files and extract key information.
Handles both .m4 source files and .md generated files.
"""

import os
import re
import json
import sys
from pathlib import Path
from typing import Dict, List, Optional, Any


def extract_ticker_from_filename(filename: str) -> str:
    """Extract ticker from filename like 'V.m4' or '900.HK.md'"""
    # Remove file extension
    ticker = os.path.splitext(filename)[0]
    return ticker


def parse_m4_file(filepath: Path) -> Optional[Dict[str, Any]]:
    """Parse an m4 file to extract theworks macro parameters."""
    try:
        content = filepath.read_text(encoding='utf-8', errors='ignore')
    except Exception as e:
        print(f"Error reading {filepath}: {e}", file=sys.stderr)
        return None
    
    # Look for theworks macro call
    # Pattern matches: theworks(arg1, arg2, {arg3}, arg4, arg5, arg6)
    # Args can be quoted or not, and can span multiple lines
    pattern = r'theworks\s*\(\s*([^,]+),\s*([^,]+),\s*\{([^}]*)\},\s*([^,]+),\s*([^,]+),\s*([^)]+)\)'
    
    match = re.search(pattern, content, re.DOTALL)
    if not match:
        return None
    
    groups = match.groups()
    if len(groups) < 6:
        return None
    
    # Clean up each field
    def clean_field(s: str) -> str:
        s = s.strip()
        # Remove quotes if present
        if s.startswith('"') and s.endswith('"'):
            s = s[1:-1]
        if s.startswith("'") and s.endswith("'"):
            s = s[1:-1]
        return s.strip()
    
    filename = filepath.name
    ticker = extract_ticker_from_filename(filename)
    
    # Determine exchange from ticker
    exchange = infer_exchange(ticker)
    
    return {
        'ticker': ticker,
        'company_name': clean_field(groups[3]),
        'thesis': clean_field(groups[0]),
        'analyst': clean_field(groups[1]),
        'sector': clean_field(groups[4]),
        'position': 'long',
        'exchange': exchange,
        'source_url': clean_field(groups[5]),
        'quote': clean_field(groups[2]),
        'file': str(filepath),
        'file_type': 'm4'
    }


def parse_md_file(filepath: Path) -> Optional[Dict[str, Any]]:
    """Parse a markdown file to extract frontmatter and content."""
    try:
        content = filepath.read_text(encoding='utf-8', errors='ignore')
    except Exception as e:
        print(f"Error reading {filepath}: {e}", file=sys.stderr)
        return None
    
    # Extract frontmatter
    frontmatter_pattern = r'^---\s*\n(.*?)\n---\s*\n'
    front_match = re.search(frontmatter_pattern, content, re.DOTALL)
    
    metadata = {}
    if front_match:
        frontmatter = front_match.group(1)
        # Parse key: value pairs
        for line in frontmatter.split('\n'):
            if ':' in line:
                key, value = line.split(':', 1)
                metadata[key.strip()] = value.strip()
    
    # Extract title/company name from first heading
    title_pattern = r'^#\s+(.+)$'
    title_match = re.search(title_pattern, content, re.MULTILINE)
    company_name = title_match.group(1).strip() if title_match else ''
    
    # Extract ticker from filename
    filename = filepath.name
    ticker = extract_ticker_from_filename(filename)
    
    # Determine exchange from ticker
    exchange = infer_exchange(ticker)
    
    # Extract tags if present
    tags = []
    if 'tags' in metadata:
        tags_str = metadata['tags']
        # Parse tags like [tag1, tag2] or single tag
        tags_match = re.findall(r'\[(.*?)\]', tags_str)
        if tags_match:
            tags = [t.strip().strip('"\'') for t in tags_match[0].split(',')]
        else:
            tags = [tags_str.strip('"\'')]
    
    # Determine position from file path or tags
    position = 'short' if '/short/' in str(filepath) else 'long'
    for tag in tags:
        if 'long' in tag.lower():
            position = 'long'
        elif 'short' in tag.lower():
            position = 'short'
    
    return {
        'ticker': ticker,
        'company_name': company_name,
        'thesis': metadata.get('thesis', ''),
        'analyst': metadata.get('analyst', ''),
        'sector': metadata.get('sector', ''),
        'position': position,
        'exchange': exchange,
        'tags': tags,
        'source_url': metadata.get('url', ''),
        'file': str(filepath),
        'file_type': 'md'
    }


def infer_exchange(ticker: str) -> str:
    """Infer exchange from ticker suffix or format."""
    if ticker.endswith('.HK'):
        return 'Hong Kong'
    elif ticker.endswith('.TO') or ticker.endswith('.TSX'):
        return 'Toronto'
    elif ticker.endswith('.T') or ticker.endswith('.TYO'):
        return 'Tokyo'
    elif ticker.endswith('.KRX'):
        return 'Korea'
    elif ticker.endswith('.PA') or ticker.endswith('.BVME'):
        return 'Europe'
    elif ticker.endswith('.AX'):
        return 'Australia'
    elif ticker.endswith('.V'):
        return 'TSX Venture'
    elif ticker.endswith('.AEV'):
        return 'Athens'
    elif ticker.endswith('.TOK'):
        return 'Tokyo'
    elif re.match(r'^[0-9]{4}$', ticker):
        return 'Hong Kong'
    elif re.match(r'^[0-9]{4}\.T$', ticker):
        return 'Tokyo'
    else:
        # Assume US for tickers without suffix
        return 'US'


def scan_directory(base_path: Path) -> List[Dict[str, Any]]:
    """Scan directory for both .m4 and .md files."""
    results = []
    
    # Scan for m4 files (typically in long/)
    for m4_file in base_path.rglob('*.m4'):
        data = parse_m4_file(m4_file)
        if data:
            results.append(data)
    
    # Scan for md files (typically in short/)
    for md_file in base_path.rglob('*.md'):
        data = parse_md_file(md_file)
        if data:
            results.append(data)
    
    return results


def main():
    # Default to current directory or use command line argument
    if len(sys.argv) > 1:
        base_path = Path(sys.argv[1])
    else:
        # Try to find trading.wiki directory
        base_path = Path('.')
        # Check if we're in the trading.wiki directory
        if not (base_path / 'long').exists() and not (base_path / 'short').exists():
            # Try ~/devel/trading.wiki
            home_path = Path.home() / 'devel' / 'trading.wiki'
            if home_path.exists():
                base_path = home_path
    
    if not base_path.exists():
        print(f"Error: Directory {base_path} does not exist", file=sys.stderr)
        sys.exit(1)
    
    results = scan_directory(base_path)
    
    # Sort by position (long/short) then by ticker
    results.sort(key=lambda x: (x['position'], x['ticker']))
    
    # Output as JSON to stdout
    json.dump(results, sys.stdout, indent=2, ensure_ascii=False)
    print()  # Newline at end


if __name__ == '__main__':
    main()
