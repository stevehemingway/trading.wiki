import os
import yaml
import csv
import re

def extract_frontmatter(file_path):
    with open(file_path, 'r') as file:
        content = file.read()
        frontmatter_match = re.match(r'^---\s*\n(.*?)\n(---|\.\.\.)\s*\n', content, re.DOTALL)
        if frontmatter_match:
            frontmatter_yaml = frontmatter_match.group(1)
            return yaml.safe_load(frontmatter_yaml)
    return None

def process_directory(directory_path, output_csv):
    fieldnames = set()
    data = []

    markdownfiles = [f for f in os.listdir(directory_path) if f.endswith('.md')]
    for filename in markdownfiles:
        file_path = os.path.join(directory_path, filename)
        if os.path.isfile(file_path):
            frontmatter = extract_frontmatter(file_path)
            if frontmatter:
                frontmatter['filename'] = filename
                data.append(frontmatter)
                fieldnames.update(frontmatter.keys())

    with open(output_csv, 'w', newline='') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=list(fieldnames))
        writer.writeheader()
        for row in data:
            writer.writerow(row)

# Usage
directory_path = '.'
output_csv = 'frontmatter_data.csv'
process_directory(directory_path, output_csv)
