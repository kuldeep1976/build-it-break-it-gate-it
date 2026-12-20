r"""Post-process pandoc's LaTeX before XeLaTeX. Pandoc 3.1 emits long tables whose header repeats on every page
(\endhead). When a table started right at a page break, the header printed twice. We make the header a first-page
header (\endfirsthead) with an empty repeat header. Usage: python book/tools/postprocess.py in.tex out.tex"""
import re
import sys

src = open(sys.argv[1], encoding="utf-8").read()
out, n = re.subn(r"\\midrule\\noalign\{\}\n\\endhead\n", r"\\midrule\\noalign{}\n\\endfirsthead\n\\endhead\n", src)
open(sys.argv[2], "w", encoding="utf-8").write(out)
print(f"postprocess: {n} long-table headers set to first-page only", file=sys.stderr)
