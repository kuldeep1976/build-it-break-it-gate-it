# Contributing

Corrections, suggestions and new exercises are welcome. This book was written with AI assistance and **can contain mistakes**; reports help every reader.

## Reporting a mistake

Open an [issue](https://github.com/kuldeep1976/build-it-break-it-gate-it/issues/new/choose) with the **Correction** template. Include the chapter, page or section, what is wrong, and a source if it is a factual or legal point (primary sources preferred: official documentation, regulations, standards, papers). Corrections are credited in the release notes.

## Suggesting an improvement

Open an issue with the **Suggestion** template: a missing topic, an unclear explanation, a better exercise or a real-world case (with a verifiable source).

## Changing code or text

1. Fork the repository and create a branch.
2. Keep data synthetic. Never add real personal data, credentials or client information.
3. Run `cd code && python -m pytest -q`; all tests must pass. Add a test for any new control or solution.
4. For text changes, keep the book's style: short sentences, plain English, one idea per paragraph, sources for every real-world claim with the date checked.
5. Optionally rebuild the PDF with `make pdf` (pandoc 3 and XeLaTeX).
6. Open a pull request describing what changed and why.

By contributing you agree your contribution is licensed under Apache 2.0.
