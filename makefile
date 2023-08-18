

PANDOC_ARGS=--standalone $(EXTRA_ARGS) -f gfm
# e.g. EXTRA_ARGS=-toc to produce a TOC

PANDOC=pandoc $(PANDOC_ARGS)

%.md : %.m4
	m4 $< > $@

%.docx : %.md
	$(PANDOC)   -t docx $< -o $@

%.odt : %.md
	$(PANDOC) -t odt $< -o $@

%.html : %.md
	$(PANDOC)  -t html $< -o $@

# %.pdf : %.md
#	$(PANDOC)  -t pdf $< -o $@

%.tex : %.md
	$(PANDOC)  $< -o $@
# for some reason, if you put -t tex this fails. 

%.pdf : %.yaml
	mustache $< invoice.mustache | pandoc -f gfm -o $@

# %.pdf : %.md
#	$(PANDOC) $< -o $@

%.pdf : %.tex
	pdflatex $(<:.tex=)

