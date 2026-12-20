# Build It, Break It, Gate It: build the book PDF and test the companion code. Licensed under Apache 2.0.
CHAPTERS := $(sort $(wildcard book/chapters/*.md))
DESIGN := book/metadata.yaml book/style.tex book/frontmatter.tex book/backcover.tex book/filters/boxes.lua
.PHONY: pdf test all clean
all: test pdf
pdf: dist/build-it-break-it-gate-it.pdf
dist/build-it-break-it-gate-it.pdf: $(DESIGN) $(CHAPTERS)
	mkdir -p dist
	pandoc book/metadata.yaml $(CHAPTERS) -H book/style.tex -B book/frontmatter.tex -A book/backcover.tex \
	  --lua-filter=book/filters/boxes.lua --pdf-engine=xelatex --highlight-style=tango -o $@
test:
	cd code && PYTHONDONTWRITEBYTECODE=1 python -m pytest -q -p no:cacheprovider
clean:
	rm -rf dist
