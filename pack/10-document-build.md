# 10. Document build

On approval, build three Word files from the approved Markdown:

- `<Prefix>_Resume_<Company>_<Role>.docx`
- `<Prefix>_Cover_Letter_<Company>_<Role>.docx`
- `<Prefix>_Resume_Cover_<Company>_<Role>.docx` (both, the letter on a new page)

`<Prefix>` comes from `candidate.json`. Then convert to PDF, run `build/check_docx.py`, look at the page images,
fix any failure, and send the files to the person. A full second resume page in LibreOffice may become three
pages in Word: say so, or trim Technical Skills.
