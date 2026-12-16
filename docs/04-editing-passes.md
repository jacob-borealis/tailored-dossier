# 4. The four editing passes

Run separately and in order, each reported to the person with what it changed.

1. **Claims check.** Every sentence against the ledger. Job titles never change. Scope words match ownership:
   "coordinated" is not "built", "co-led" is not "led". New inferences become numbered flags.
2. **AI-tell pass.** Search for the catalog's banned words, phrases and structures (`pack/06-ai-tells-and-voice.md`)
   and review each hit. Only real tells are touched; approved canonical text is exempt unless the person flags it.
3. **Voice pass.** Declarative sentences, no rhetorical questions, no throat-clearing openers, no contractions in
   formal documents, the person's own rhythm kept. No phrase repeated across the resume, letter and answers.
4. **ATS pass.** The rules for the applicant-tracking system the posting uses (`pack/07-ats-rules.md`); unknown
   systems get the strictest rules.

Some of this is mechanical and is checked again after the build: `build/check_docx.py` counts words, bullets,
em-dashes and bold runs, finds banned words, checks for duplicate opening verbs, and compares the Word file's
text with the approved Markdown so nothing changes between approval and upload.
