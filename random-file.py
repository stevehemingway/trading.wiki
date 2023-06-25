#!/usr/bin/env python
import os
import random
import sys
import argparse

def select_random_file(directory, extension):
  """Selects a random file from the files in the given directory.

  Args:
    directory: The directory to search.

  Returns:
    The path to the randomly selected file.
  """

  # Get a list of all the files in the directory.
  files = os.listdir(directory)

  # Filter the list to only include files with the specified extension.
  filtered_files = [file for file in files if file.endswith(extension)]

  # If there are no files in the directory, return None.
  if not filtered_files:
    return None

  # Choose a random file from the list.
  random_file = random.choice(filtered_files)

  # Return the path to the random file.
  return os.path.join(directory, random_file)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('-d', '--directory', default='.')
    parser.add_argument('-e', '--extension', default='.md')
    args = parser.parse_args()
    print(select_random_file(args.directory, args.extension))

main()

