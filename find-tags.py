#!/usr/bin/env python3
# vim: set number:
# vim: shiftwidth=4:
# must be run via an interpreter in the conda env.
import frontmatter
import argparse
import io
import glob

"""
def notused():
 if post.get('author') == None:
 post['author'] = "alex"
 # Save the modified file
 newfile = io.open(fname, 'w', encoding='utf8')
 frontmatter.dump(post, newfile)
 newfile.close()
"""

def main():
 parser = argparse.ArgumentParser()
 parser.add_argument("extension", type=str, help="extension for filenames", default="md", nargs='?')
 parser.add_argument("directory", type=str, help="directory to search", default=".", nargs='?')
 parser.add_argument("--list-notags", action='store_true', help="list files with no tags")
 args = parser.parse_args()

 dirspec = (f"{args.directory}/*.{args.extension}")
 print(f"looking in {dirspec}")
 for fname in glob.glob(dirspec):
    print(f"file: {fname}")
    try:
        with io.open(fname, 'r', encoding='utf-8') as f:
            # Parse file's front matter
            post = frontmatter.load(f)
            if post.metadata:
                print(fname)
                print(post.metadata)
            if args.list_notags and 'tags' not in post.metadata:
                print(f"{fname} has no tags")
        """
        if post.metadata:
            if tag_to_find in post.metadata['tags']:
                print(fname)
        """
    except UnicodeDecodeError:
        print(f"Encoding error in file {fname}")

if __name__ == "__main__":
 main()
