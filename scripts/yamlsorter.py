# vim: noai:syntax=python:ts=2:sw=2:spell!

import yaml
import frontmatter
import argparse

def get_yaml(f):
  pointer = f.tell()
  if f.readline() != '---\n':
    f.seek(pointer)
    return ''
  # readline = iter(f.readline, '')
  # readline = iter(next(readline), '---\n')
  
  print("yaml data {}".f.readline())
  yaml_string = ''
  for line in f:
    yaml_string.join(line)
  return ''.join(iter(f.readline, '---\n'))

def read_yaml_file(filename):
  """Reads a YAML file and returns a dictionary of the YAML tags and their values.

  Args:
    filename: The name of the YAML file to read.

  Returns:
    A dictionary of the YAML tags and their values.
  """

  with open(filename, "r") as f:
      yaml_data = yaml.safe_load(get_yaml(f))
      # yaml_data = yaml.safe_load(f)
      text = f.read()

  return [yaml_data, text]

def write_yaml_file(filehandle, yaml_data):
  """Writes a YAML file with the given dictionary of YAML tags and their values.

  Args:
    filename: The name of the YAML file to write.
    yaml_data: A dictionary of the YAML tags and their values.
  """
  yaml.dump(yaml_data, filehandle, default_flow_style=False)

def main():
  """The main function.
  """

  # Get the name of the input file.
  # input_filename = input("Enter the name of the input file: ")
  parser = argparse.ArgumentParser()
  parser.add_argument("filename")
  args = parser.parse_args()

  # Read the YAML file.
  input_filename = args.filename
    #  (yaml_data, text) = read_yaml_file(input_filename)
  with open(input_filename, 'r') as f:
   #  yaml_data = frontmatter.load(f)
    file_as_string = f.read()
    print("read string {}".format(file_as_string))
    yaml_data = frontmatter.parse(file_as_string)
  print("yaml data")
  print(yaml_data)
  input("pause")
  print(yaml_data['tags'])
  input("pause")
    
  # print("yaml data:\n{}".format(yaml_data.content))
  print("fontmatter {}:".format(frontmatter.dumps(yaml_data)))
  # print("yaml data # of items: {}".format(len(yaml_data.keys())))
  input("pause")
  
  # Order the YAML tags alphabetically.
  # yaml_data = {k: v for k, v in sorted(yaml_data.items())}

  # Write the YAML file with the ordered tags.
  with open(input_filename, "w") as f:
    write_yaml_file(f, yaml_data)
    f.write(text)

if __name__ == "__main__":
  main()

