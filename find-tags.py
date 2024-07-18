#!/usr/bin/env python3
# vim: set number:
# vim: shiftwidth=4:
# must be run via an interpreter in the conda env.
import frontmatter
import argparse
# import sys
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
    parser.add_argument("extension", type=str, help="extension for filenames", default="md")
    parser.add_argument("directory", type=str, help="directory to search", default=".")
    args = parser.parse_args()
    
    dirspec = (f"{args.directory}/*.{args.extension}")
    print(f"looking in {dirspec}")
    for fname in glob.glob(dirspec):
        print(fname)
        #        input("hit enter")
        try:
            with io.open(fname, 'r', encoding='utf-8') as f:
                # Parse file's front matter
                    post = frontmatter.load(f)
                    # doesn't work for ESTA.md
                    if post.metadata:
                        if tag_to_find in post.metadata['tags']:
                            print(fname)
        except frontmatter.ParseException: 
            print("could not load frontmatter for {}".format(fname))
        except UnicodeDecodeError:
            print(f"Encoding error in file {fname}")


if __name__ == "__main__":
    main()
