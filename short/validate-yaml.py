#!/usr/bin/env python3
import yaml
import argparse

def validate_yaml_frontmatter(file_path):
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            content = file.read()

            # Extract YAML frontmatter
            if content.startswith('---'):
                end_index = content.find('---', 3)
                if end_index != -1:
                    yaml_content = content[3:end_index].strip()
                    # Parse the YAML content
                    yaml_data = yaml.safe_load(yaml_content)
                    print("YAML frontmatter is valid.")
                    return yaml_data
                else:
                    print("YAML frontmatter end marker '---' not found.")
            else:
                print("YAML frontmatter start marker '---' not found.")
    except yaml.YAMLError as e:
        print(f"Error parsing YAML: {e}")
    except FileNotFoundError:
        print(f"File not found: {file_path}")
    except Exception as e:
        print(f"An error occurred: {e}")



def main():
    # Create an ArgumentParser object
    parser = argparse.ArgumentParser(description="Process a filename from the command line.")

    # Add a positional argument for the filename
    parser.add_argument('filename', type=str, help='The name of the file to process')

    # Parse the command-line arguments
    args = parser.parse_args()

    # Access the filename from the parsed arguments
    filename = args.filename
    print(f"The provided filename is: {filename}")

    validate_yaml_frontmatter(filename)

if __name__ == "__main__":
    main()
