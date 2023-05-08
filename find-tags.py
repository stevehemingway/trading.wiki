# vim: set number:
# vim: shiftwidth=4:
# must be run via an interpreter in the conda env.
#!/usr/bin/env python3
import frontmatter
import sys
import io
import glob

# post = frontmatter.load(sys.argv[1])

##print(post)
##
##print(post.keys)
##
##print(post['tags'])
##
##print(post.metadata)

def notused():
    if post.get('author') == None:
        post['author'] = "alex"
        # Save the modified file
        newfile = io.open(fname, 'w', encoding='utf8')
        frontmatter.dump(post, newfile)
        newfile.close()


def main():
    path = "*.md"        
    if len(sys.argv) < 2:
        print("usage: {} <tag to find> [directory]".format(sys.argv[0]))
        exit()
    if len(sys.argv) == 3:
        path = sys.argv[2]+"/"+path
    tag_to_find = sys.argv[1]
    for fname in glob.glob(path):
        # print(fname)
        with io.open(fname, 'r') as f:
            # Parse file's front matter
            try:
                post = frontmatter.load(f)
                # doesn't work for ESTA.md
                if post.metadata:
                    if tag_to_find in post.metadata['tags']:
                        print(fname)
            except: 
                print("could not load frontmatter for {}".format(fname))

main()
