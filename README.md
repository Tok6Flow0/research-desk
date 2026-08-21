# Research Desk

A method and a prompt library for doing investment research with AI — sourced, dated, and defensible.

Built for analysts, portfolio managers, wealth managers, and sophisticated investors. Assumes finance knowledge. Assumes no AI experience.

**→ [Read it as a site](https://adjdunn.github.io/research-desk/)**

---

## Two things live here, and they don't mix

**[`/process`](process)** — a guided workflow. Four stages, one long conversation, ending in a research note you can defend. Use this when you're learning a new area from scratch and need the whole picture.

**[`/prompts`](prompts)** — self-contained prompts. Each one is a single drop-in task with its own sourcing standards built in. Use these when you know exactly what you want and don't need a whole thread.

Same standards, different shapes. The process teaches a method; the prompts are what you reach for once you have it.

---

## Structure

```
/process              The four-stage workflow
  01-setup            The opener prompt
  02-research         Prompt library: utility moves and domain questions
  03-synthesize       Structure, write, and the fresh-eyes pass

/prompts              18 standalone prompts, one per file

/course               Teaching materials
  syllabus-template   Module syllabus (Word)
  walkthrough         Facilitator run-sheet, prompts in order

/reference            Background
  module-inventory    Research components and what each covers
  what-makes-good     Industry analysis fundamentals, no AI

/assets               Process diagram (SVG)

/docs                 The published site — generated, do not edit by hand
build-site.py         Regenerates /docs from /process and /prompts
```

---

## The process, in short

1. **Set up the research** — opener prompt, goals, standards
2. **Run the research** — ask, push back, verify, repeat
3. **Synthesize** — extract findings into an artifact
4. **Evaluate** — check accuracy, sourcing, quality

Stage 2 is a loop, not a step. Stage 4 happens in a **new conversation** — a model won't honestly critique work it just produced.

---

## The standards

Every prompt here carries the same sourcing discipline. It is the part worth copying into prompts you write yourself.

- Cite a source and date for every figure
- Prefer filings, transcripts, regulatory documents, government data
- Never treat syndicated market research as fact
- If you can't open and read the source, don't state the number — say where it lives
- Leave cells blank rather than filling them with guesses
- An unverifiable figure is a lead, not a finding

The opener names this block "the research standards" so it can be recalled later in one line rather than re-pasted. Every prompt in `/process/02-research.md` ends with that recall line for exactly this reason: discipline decays over a long thread.

---

## The site

`docs/index.html` is one self-contained file — no framework, no build step at runtime, no external assets beyond a Google Fonts stylesheet. It works opened straight off disk, from any static host, or from GitHub Pages.

Every prompt has its own URL, so you can link to one mid-demo:

| Route | Page |
|---|---|
| `#/` | Home — the two tracks |
| `#/prompts` | The standalone prompt library |
| `#/01` … `#/18` | One page per standalone prompt |
| `#/process` | The four-stage diagram and hub |
| `#/process/setup` | The opener |
| `#/process/research` | All 79 research prompts, grouped and searchable |
| `#/process/synthesize` | Propose the structure, then write the note |
| `#/process/evaluate` | The fresh-eyes pass |

To rebuild after editing any prompt:

```bash
python build-site.py
```

It parses the markdown in `/process` and `/prompts` and reports the counts, so a broken parse is visible immediately. Everything human-facing that isn't in the source markdown — the category labels, the "why an analyst asks this" lines, the field notes — lives in the tables at the top of `build-site.py`.

---

## Publishing this elsewhere

**To Notion:** import the folder directly. Notion converts markdown to pages and preserves the folder hierarchy as nested pages. Code blocks survive intact — this is why prompts are stored as markdown rather than Word.

**To a static site generator:** the markdown works as-is with Docusaurus, MkDocs, Astro, or Eleventy. The numbered filenames give you ordering for free.

**One caution:** don't publish prompts through a rich-text editor that autocorrects quotes. Straight quotes become curly quotes, and prompts arrive mangled when copied. Keep prompts in markdown or plain text end to end.

---

## Hosting

`docs/` is the whole site — one HTML file plus a config. Both hosts serve the same bytes from the same folder, so there is only ever one build to keep straight.

**GitHub Pages** — Settings → Pages → source `main` / `/docs`. Already configured; redeploys on push.

**Vercel** — import the repo and set **Root Directory** to `docs`, with no build command and no framework preset. `docs/vercel.json` supplies the response headers. Redeploys on push.

Anywhere else: upload `docs/index.html`. It has no server-side dependency — the routing is all hash-based, so a plain static host is enough.

---

## License

[MIT](LICENSE). The prompts, the process, and the site are yours to use, adapt, and teach from. Attribution appreciated, not required.
