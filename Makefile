# Practical AIDLC: build the book PDF and test the companion code. Licensed under Apache 2.0.
CHAPTERS := $(sort $(wildcard book/chapters/*.md))
.PHONY: pdf test all clean
all: test pdf
pdf: dist/practical-aidlc.pdf
dist/practical-aidlc.pdf: book/metadata.yaml book/frontmatter.tex $(CHAPTERS)
	mkdir -p dist
	pandoc book/metadata.yaml $(CHAPTERS) -B book/frontmatter.tex --pdf-engine=xelatex --highlight-style=tango -o $@
test:
	cd code && PYTHONDONTWRITEBYTECODE=1 python -m pytest -q -p no:cacheprovider
clean:
	rm -rf dist
