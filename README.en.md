# Skills for Italian-language content

[![Test](https://github.com/giuseppemartella/skill-contenuti-it/actions/workflows/test.yml/badge.svg)](https://github.com/giuseppemartella/skill-contenuti-it/actions/workflows/test.yml)
![MIT License](https://img.shields.io/badge/license-MIT-blue)

Claude Code skills for writing and reviewing Italian texts for Google and for generative engines (SEO, GEO and AEO). Most tools of this kind are built for English; these rules start from Italian.

*[Versione italiana](README.md)*

## What’s inside

This repository is a plugin marketplace. It currently holds one plugin, **scrittura-it**, with three skills:

| Skill | What it does | Command |
|---|---|---|
| **scrittura-naturale** | Finds the typical patterns of AI writing in Italian (the “it’s not X, it’s Y” contrast, “in today’s world” openers, filler transitions, English calques, hollow promises, uniform rhythm) and suggests rewrites | `/scrittura-it:scrittura-naturale text.md` |
| **citabilita** | Checks whether an article can be cited by generative engines: a direct answer under each heading, self-contained sections, headings that name the topic, descriptive link text, a list of acronyms to explain, figures with year and source | `/scrittura-it:citabilita https://…` |
| **stesura-seo-geo** | From keyword to article: capped research, brief and outline for approval, drafting, final checks with the other two skills | `/scrittura-it:stesura-seo-geo "keyword"` |

The skills also trigger on their own when a request matches. They answer in Italian.

## Install

```bash
claude plugin marketplace add giuseppemartella/skill-contenuti-it
claude plugin install scrittura-it@martella-skill
```

The scripts use only the Python 3.9+ standard library.

## How it works

Each skill splits the work in two: a **script** runs the mechanical checks (regular expressions, counts, heading structure) and writes a Markdown or JSON report; the **model** judges borderline cases, runs the checks a script can’t, and writes the suggestions. The scripts also run on their own and read Markdown, plain text, Word (.docx), HTML and URLs.

## Quality

- **Automated tests** on the scripts and on repository consistency, on every push, with Python 3.11 and 3.13.
- **Eval cases** for `claude plugin eval`: for each skill, three prompts where it should trigger and one where it shouldn’t, with grading criteria written in advance.
- **Export check** before every push, so client names, local paths or credentials never get published by mistake.

## Limits

Scores are indicative. Thresholds and bands are starting values to calibrate on your own texts (the index bands live in the code, `FASCE` in `naturale.py`, not in the thresholds file; long sentences are counted by splitting words on spaces); they were not calibrated in 0.2.0, because I had no suitable set of texts to compare. Web pages are read from HTML without running JavaScript.

## License

[MIT](LICENSE).

## Author

Giuseppe Martella, SEO content writer and trainer based in Rome. [giuseppemartella.it](https://giuseppemartella.it) · [LinkedIn](https://www.linkedin.com/in/giuseppe-martella-seo-copywriter/)
