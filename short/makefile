sources = $(wildcard *.m4)
targets = $(patsubst %.m4,%.md,$(sources))

%.md : %.m4
	m4 $< >$@

test: 
	echo $(sources:.m)

all: $(targets)

.PHONY : all
