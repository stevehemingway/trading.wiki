# include ~/development/scripts/implicit.makefile

# PANDOC_ARGS=--standalone $(EXTRA_ARGS) -f gfm
# e.g. EXTRA_ARGS=-toc to produce a TOC

# PANDOC=pandoc $(PANDOC_ARGS)

%.md : %.m4
	m4 $< >$@

mds = $(patsubst %.m4,%.md,$(wildcard *.m4))

chks := $(patsubst %.md,.%.chk,$(mds))

all : $(mds)

.PHONY : all

.PRECIOUS: $(mds) 
