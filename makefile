# Recursively build every .m4 file into .md under the current
# directory and in all subdirectories.

# If built with "make -j" or similar, subdirectories are built in parallel too.
# The M4 macro processor is invoked as:
#     m4 input.m4 > output.md
# Nothing is hard-coded about pandoc here; downstream rules can
# add more transformations on top of the generated Markdown if they wish.

.SUFFIXES:                 # clear built-in suffix rules
.SUFFIXES: .m4 .md

# Single suffix rule: turn *.m4 into *.md
.m4.md:
	m4 '$<' >'$@'

# A rule that covers any directory name: "make subdir" runs
# make in that directory and stops the current one from trying
# to build anything afterwards.
%:
	$(MAKE) -C '$@'

# Build everything in the current directory.
MDS     := $(wildcard *.m4)
MD_OUTS := $(patsubst %.m4,%.md,$(MDS))

.PHONY: all recurse subdirs clean

all: $(MD_OUTS) recurse

# Alias in case "subdirs" is clearer than "recurse".
subdirs: recurse

# Call make in every immediate subdirectory that contains its own makefile.
recurse:
	@for d in */; do \
		if [ -f "$$d/Makefile" -o -f "$$d/makefile" ]; then \
			$(MAKE) -C "$$d" || exit $$?; \
		fi \
	done

clean:
	rm -f *.md
	@for d in */; do \
		if [ -f "$$d/Makefile" -o -f "$$d/makefile" ]; then \
			$(MAKE) -C "$$d" clean; \
		fi \
	done
