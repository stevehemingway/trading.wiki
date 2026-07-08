import os
# bring back files from the dead.

def create_files_from_list(input_file):
    # Read the list of filenames from the input file
    with open(input_file, 'r') as f:
        filenames = f.read().splitlines()

    # Create a directory to store the files
    output_dir = 'created_files'
    os.makedirs(output_dir, exist_ok=True)

    # Create each file in the list
    for filename in filenames:
        filename = filename+".m4"
        file_path = os.path.join(output_dir, filename)
        try:
            with open(file_path, 'w') as f:
                f.write(f"This is the content of {filename}")
            print(f"Created file: {filename}")
        except IOError as e:
            print(f"Error creating file {filename}: {e}")

    print(f"File creation complete. Files are stored in the '{output_dir}' directory.")

# Specify the input file containing the list of filenames
input_file = 'file_list.txt'

# Call the function to create the files
create_files_from_list(input_file)
