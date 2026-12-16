# build

Run from the repository root.

1. `node build/build_docx.js applications/<company>/<role>` builds the three Word files from the approved drafts.
2. `soffice --headless --convert-to pdf --outdir <pdfdir> applications/<company>/<role>/*.docx` for page counts.
3. `python3 build/check_docx.py applications/<company>/<role> <pdfdir>` runs the checks; exit 1 on any failure.
4. Look at page 2 of the resume (`pdftoppm -jpeg -r 50 -f 2 -l 2 <pdf> page`): a full page may overflow in Word.

Needs Node.js with `docx` (`npm install` here), LibreOffice, Poppler, and the Carlito font (metric-compatible
with Calibri) for faithful page counts.
