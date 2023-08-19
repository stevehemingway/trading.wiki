include ~/dev/scripts/implicit.makefile

# PANDOC_ARGS=--standalone $(EXTRA_ARGS) -f gfm
# e.g. EXTRA_ARGS=-toc to produce a TOC

# PANDOC=pandoc $(PANDOC_ARGS)

mds = $(wildcard *.md)

chks := $(mds:.md=.chk)

all : $(chks)

.PHONY : all
