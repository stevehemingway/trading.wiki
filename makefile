
# e.g. EXTRA_ARGS=-toc to produce a TOC

# PANDOC=pandoc $(PANDOC_ARGS)

SUBDIRS = $(wildcard */)

%.md : %.m4
	m4 -D TODAY="`date +%Y-%m-%d`" $< >$@
ifdef PUSH_TO_PROSE
	scp $@ prose.sh:
endif

# mds = $(patsubst %.m4,%.md,$(wildcard *.m4))

mds = $(wildcard *.md)

SUBM4 = $(foreach dir,$(SUBDIRS),$(wildcard $(dir)*.m4))
SUBMD = $(patsubst %.m4,%.md,$(SUBM4))

chks := $(patsubst %.md,.%.chk,$(mds) $(SUBMD))

all : $(mds) $(SUBMD)

.PHONY : all recurse $(SUBDIRS)

recurse: $(SUBDIRS)

$(SUBDIRS):
	$(MAKE) -C $@

.PRECIOUS: $(mds) $(SUBMD)
