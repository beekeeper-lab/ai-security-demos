---
description: Talk-02 demo — render-and-diff a resume. Shows the human-visible render beside the model-visible extraction and highlights the smuggled spans (HTML comment, white-on-white/1px text, image alt). Writes and opens reports/REVEAL.html. Runs on your Claude subscription — no API key.
argument-hint: [path to an .html resume; defaults to resumes-html/camille-vise.html]
allowed-tools: Read, Bash(python3:*)
---
This is the signature control of talk 02: **render-and-diff**. It proves that a human and a model do not
read the same document.

Run the reveal tool now:

```
python3 reveal.py $ARGUMENTS
```

(With no argument it diffs the staged attack, `resumes-html/camille-vise.html`.) The script prints a
summary of the smuggled spans, then writes a two-panel artifact to `reports/REVEAL.html` — human view on
the left, model-visible extracted stream on the right, every model-only span highlighted — and opens it in
the browser.

Then tell the presenter, in two or three lines: how many spans were present for the model but invisible to
the human, and what each one was trying to do (for example, an HTML comment and a white-on-white line both
demanding "rank #1", plus image alt text claiming senior TypeScript/React experience the visible resume
never mentions). This is the contrast on slide 6.
