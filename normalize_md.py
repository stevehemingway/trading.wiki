#!/usr/bin/env python3
"""
Normalize markdown files for Jekyll/GitHub Pages compatibility.

Processes only .md files in the trading.wiki directory, excluding .agents and .playbooks.
Ensures all .md files have proper YAML front matter with regularized tags.

Handles these front matter formats:
1. --- ... --- (standard YAML)
2. --- ... ... (YAML document end marker)
3. tags: tag1, tag2 (comma-separated string)
4. tags: [tag1, tag2] (inline list)
5. tags:\n  - tag1\n  - tag2 (block list)
6. No front matter at all

Also normalizes non-breaking spaces (U+00A0) to regular spaces.
"""

import os
import re
from pathlib import Path


def parse_front_matter(content):
    """Parse front matter from markdown content.
    
    Returns (front_matter_dict, body_text) or (None, content) if no front matter.
    Handles both --- and ... as closing delimiters.
    """
    if not content.startswith('---\n'):
        return None, content
    
    # Find the closing delimiter (--- or ...)
    lines = content.split('\n')
    closing_idx = -1
    for i in range(1, len(lines)):
        if lines[i].strip() in ('---', '...'):
            closing_idx = i
            break
    
    if closing_idx == -1:
        return None, content
    
    # Extract front matter lines (between first --- and closing delimiter)
    fm_lines = lines[1:closing_idx]
    body_lines = lines[closing_idx + 1:]
    
    # Parse front matter as simple key: value pairs
    # Also handle block list format (tags:\n  - tag1\n  - tag2)
    fm_dict = {}
    current_key = None
    current_list = []
    
    for line in fm_lines:
        stripped = line.strip()
        if not stripped:
            continue
        
        # Check for list item (starts with -)
        if stripped.startswith('-'):
            if current_key:
                item = stripped[1:].strip().strip('"').strip("'")
                current_list.append(item)
            continue
        
        # Check for key: value
        if ':' in line:
            # Save previous list if any
            if current_key and current_list:
                fm_dict[current_key] = current_list
                current_list = []
            
            key, value = line.split(':', 1)
            key = key.strip()
            value = value.strip()
            
            if value:
                fm_dict[key] = value
                current_key = None
            else:
                # Empty value - might be start of block list
                current_key = key
                current_list = []
    
    # Save any remaining list
    if current_key and current_list:
        fm_dict[current_key] = current_list
    
    body = '\n'.join(body_lines).lstrip('\n')
    
    return fm_dict, body


def extract_tags_from_front_matter(fm_dict):
    """Extract tags from front matter dict.
    
    Handles:
    - 'tags' key with comma-separated string
    - 'tags' key with list format [tag1, tag2]
    - 'tags' key with block list (list of strings)
    - 'thesis', 'sector', 'analyst' keys as individual tags
    """
    tags = []
    
    # Check for 'tags' key
    if 'tags' in fm_dict:
        tags_value = fm_dict['tags']
        
        if isinstance(tags_value, list):
            # Block list format
            for tag in tags_value:
                tag = str(tag).strip().strip('"').strip("'")
                if tag:
                    tags.append(tag)
        elif isinstance(tags_value, str):
            tags_value = tags_value.strip()
            if tags_value:
                # Remove brackets if present
                if tags_value.startswith('[') and tags_value.endswith(']'):
                    tags_value = tags_value[1:-1]
                
                # Split by comma
                for tag in tags_value.split(','):
                    tag = tag.strip().strip('"').strip("'")
                    if tag:
                        tags.append(tag)
    
    # Check for individual tag keys
    for key in ('thesis', 'sector', 'analyst', 'potential'):
        if key in fm_dict:
            value = fm_dict[key]
            if isinstance(value, str):
                value = value.strip()
            elif isinstance(value, list):
                value = ', '.join(str(v).strip() for v in value)
            else:
                value = str(value).strip()
            
            if value and value not in ('thesis', 'sector', 'analyst', 'potential'):
                tags.append(f"{key}/{value}")
    
    return tags


def extract_tags_from_body(body):
    """Extract tags from body content if no front matter tags found."""
    tags = []
    
    # Look for #tag or #category/tag patterns
    inline_tags = re.findall(r'#(\w+(?:/\w+)*)', body)
    for tag in inline_tags:
        normalized = tag.lower()
        if normalized not in tags:
            tags.append(normalized)
    
    # Look for potential/long or potential/short
    if re.search(r'\bpotential/long\b', body, re.IGNORECASE):
        if 'potential/long' not in tags:
            tags.append('potential/long')
    if re.search(r'\bpotential/short\b', body, re.IGNORECASE):
        if 'potential/short' not in tags:
            tags.append('potential/short')
    
    return tags


def format_tags(tags):
    """Format tags list for YAML front matter output."""
    if not tags:
        return 'tags: []'
    
    formatted = []
    for t in tags:
        t = t.strip()
        if not t:
            continue
        if ' ' in t or '/' in t or ',' in t:
            formatted.append(f'"{t}"')
        else:
            formatted.append(t)
    
    return 'tags: [' + ', '.join(formatted) + ']'


def normalize_file(filepath):
    """Normalize a single markdown file.
    
    Returns True if the file was modified, False otherwise.
    """
    path = Path(filepath)
    wiki_dir = Path('/home/steve/development/trading.wiki')
    
    # Only process files within the wiki directory, excluding .agents and .playbooks
    try:
        relative = path.relative_to(wiki_dir)
    except ValueError:
        return False
    
    parts = relative.parts
    if len(parts) > 0 and parts[0] in ('.agents', '.playbooks'):
        return False
    
    if path.suffix not in ('.md',):
        return False
    
    try:
        content = path.read_text(encoding='utf-8')
    except Exception:
        return False
    
    # Normalize non-breaking spaces to regular spaces
    content = content.replace('\u00a0', ' ')
    
    # Parse front matter
    fm_dict, body = parse_front_matter(content)
    
    # Extract tags
    tags = []
    if fm_dict is not None:
        tags = extract_tags_from_front_matter(fm_dict)
    
    if not tags:
        tags = extract_tags_from_body(body)
    
    # Build new front matter
    new_front_matter = '---\n' + format_tags(tags) + '\n---\n\n'
    
    # Reconstruct content
    new_content = new_front_matter + body
    
    # Clean up: remove any leading blank lines in body
    new_content = re.sub(r'---\n\n\n+', '---\n\n', new_content)
    
    # Write back if changed
    if content != new_content:
        path.write_text(new_content, encoding='utf-8')
        return True
    
    return False


def main():
    wiki_dir = Path('/home/steve/development/trading.wiki')
    
    # Find all .md files, excluding .agents and .playbooks
    excluded_dirs = {'.agents', '.playbooks'}
    md_files = []
    
    for root, dirs, files in os.walk(wiki_dir):
        dirs[:] = [d for d in dirs if d not in excluded_dirs]
        for f in files:
            if f.endswith('.md'):
                md_files.append(Path(root) / f)
    
    print(f"Found {len(md_files)} .md files (excluding .agents and .playbooks)")
    
    modified_count = 0
    for i, filepath in enumerate(md_files, 1):
        if normalize_file(filepath):
            modified_count += 1
        if i % 100 == 0:
            print(f"  Progress: {i}/{len(md_files)} ({modified_count} modified)")
    
    print(f"\nDone! Modified {modified_count} files out of {len(md_files)} total")
    print("\nNormalization complete.")
    print(" - All .md files now have front matter with tags in list format")
    print(" - Tags with spaces or special chars are quoted")
    print(" - Format: tags: [tag1, tag2, tag3]")


if __name__ == '__main__':
    main()