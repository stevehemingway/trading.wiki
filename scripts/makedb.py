import os
import yaml
import sqlite3
from pathlib import Path

def create_database_from_yaml_headers(directory):
    # Connect to SQLite database (or create if it doesn't exist)
    conn = sqlite3.connect('yaml_headers.db')
    cursor = conn.cursor()

    # Scan directory for YAML files
    yaml_files = [f for f in os.listdir(directory) if f.endswith('.yaml') or f.endswith('.yml')]

    for yaml_file in yaml_files:
        file_path = os.path.join(directory, yaml_file)
        table_name = Path(yaml_file).stem  # Use filename without extension as table name

        with open(file_path, 'r') as file:
            # Parse YAML content
            yaml_content = yaml.safe_load(file)

            if not yaml_content or not isinstance(yaml_content, dict):
                print(f"Skipping {yaml_file}: Invalid YAML structure")
                continue

            # Extract headers (keys) from YAML
            headers = list(yaml_content.keys())

            # Create table
            create_table_query = f"CREATE TABLE IF NOT EXISTS {table_name} ({', '.join([f'{header} TEXT' for header in headers])})"
            cursor.execute(create_table_query)

            # Insert data
            insert_query = f"INSERT INTO {table_name} ({', '.join(headers)}) VALUES ({', '.join(['?' for _ in headers])})"
            values = [str(yaml_content[header]) for header in headers]
            cursor.execute(insert_query, values)

    # Commit changes and close connection
    conn.commit()
    conn.close()

    print("Database created successfully!")

# Usage
directory_path = '/path/to/your/yaml/files'
directory_path = './'

create_database_from_yaml_headers(directory_path)
