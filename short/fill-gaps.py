# vim: shiftwidth=2:
# vim: softtabstop=2:
# vim: expandtab:
# vim: tabstop=2:

import os
import argparse

def create_files(filenames):
  """Creates any files in the given list that do not already exist.

  Args:
    filenames: A list of filenames.
  """
  for filename in filenames:
    if not os.path.exists(filename):
      with open(filename, 'w') as f:
        print('---', file=f)
        print('tags:', file=f)
        print('...', file=f)

def main():
  """The main function of the program.

  Args:
    args: The arguments parsed by argparse.
  """
  parser = argparse.ArgumentParser()
  # parser.add_argument('-n', '--name', help='The name of the person.')
  # parser.add_argument('-a', '--age', help='The age of the person.')
  parser.add_argument('filenames', nargs='+', help='The filenames to create.')
  args = parser.parse_args()

  # print('The name of the person is {}.'.format(args.name))
  # print('The age of the person is {}.'.format(args.age))
  actual_filenames = list(map(lambda: x, x + '.md', args.filenames))
  create_files(actual_filenames)

if __name__ == '__main__':
  main()



