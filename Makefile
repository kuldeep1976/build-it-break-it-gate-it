# Build It, Break It, Gate It: build the book PDF and test the companion code. Licensed under Apache 2.0.
CHAPTERS := $(sort $(wildcard book/chapters/*.md))
DESIGN := book/metadata.yaml book/style.tex book/frontmatter.tex book/backcover.tex book/filters/boxes.lua book/tools/postprocess.py
PDF := dist/build-it-break-it-gate-it.pdf
.PHONY: pdf test all clean
all: test pdf
pdf: $(PDF)
$(PDF): $(DESIGN) $(CHAPTERS)
	mkdir -p dist build
	pandoc book/metadata.yaml $(CHAPTERS) -H book/style.tex -B book/frontmatter.tex -A book/backcover.tex \
	  --lua-filter=book/filters/boxes.lua --highlight-style=tango -s -o build/book.tex
	python3 book/tools/postprocess.py build/book.tex build/book-final.tex
	cd build && for i in 1 2 3; do xelatex -interaction=nonstopmode -halt-on-error book-final.tex > xelatex.log 2>&1 || (tail -30 xelatex.log; exit 1); done
	cp build/book-final.pdf $@
test:
	cd code && PYTHONDONTWRITEBYTECODE=1 python -m pytest -q -p no:cacheprovider
clean:
	rm -rf dist build
