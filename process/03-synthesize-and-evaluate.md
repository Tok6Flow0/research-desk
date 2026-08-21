# The Close

Three prompts. The first two assemble the note inside the research thread. The third checks it from outside.

---

## Step 1 — Propose the structure

Ask this before asking for the note. Structure should follow what the conversation actually produced, not a template decided in advance.

```
We're done researching. Before you write anything, propose a structure for the
note.

Base it on what this conversation actually covered and what turned out to
matter — not on a standard outline. For each section you propose, tell me in one
line why it earns its place.

Also tell me which tables or charts from our conversation should appear in the
note, and where.

Flag anything we discussed that you think is too thin to include, and anything
you think belongs but we didn't cover.

Don't write the note yet.
```

Adjust what comes back. Cut sections, reorder, add. Then move on.

---

## Step 2 — Write the note

```
Now write the note using the structure we agreed, and give it to me as a Word
document I can download.

Re-read the research standards from the start of this conversation and apply
them to every line of the note.

RULES FOR THE NOTE

Use only what's in this conversation. Do not introduce new claims, new figures,
or new sources at the writing stage. If a section feels thin, leave it thin and
tell me.

Do not harden anything. If you told me something tentatively, or hedged it, or
labelled it an inference, it must carry those qualifications into the note. A
claim that was uncertain in the conversation is uncertain in the note.

Mark every substantive claim as one of three things: sourced, inferred, or
unverified. Sourced claims carry their citation and date inline.

Keep my technical level. Same as we've been working at.

VISUALS

Rebuild the tables and charts we agreed on directly in the document — don't
refer back to earlier messages.

Every visual carries its sources and dates, either in the caption or in the
table itself. If a visual mixes sourced and estimated figures, mark which cells
are which.

Include a visual only if it shows something the text can't say as well. Do not
add decorative charts.

REQUIRED SECTIONS, wherever they best fit

- Findings. What we actually established, not a recap of topics covered.
- What this means for an investor. One to three specific ways this research
  informs an investment decision. Be concrete. If the honest answer is that it
  doesn't yet, say that.

APPENDICES

- Sources. Everything cited, with tier, date, and link.
- Open questions. What we couldn't answer or verify, why, and where a person
  would go to get it.

After the document, tell me separately: what's the weakest part of this, and
what would you want to verify before anyone relied on it?
```

**If your tool can't create files:** ask for the note in markdown instead, then paste it into Word. Charts won't survive that path — ask for tables, which do.

---

## Step 3 — The fresh-eyes pass

**Open a new conversation.** Upload or paste the finished note. This matters — a model that produced the work won't criticize it honestly.

```
Attached is a research note written by someone else. I want a hard review before
I rely on it.

You don't have the underlying research, so don't try to verify the facts. Tell
me instead:

1. Which claims are stated as fact but carry no source?
2. Which claims sound more confident than the evidence behind them appears to
   justify?
3. Where has a number been used without its derivation or its date?
4. Do the tables and charts show what the surrounding text claims they show?
5. What's missing that you'd expect in a note on this subject?
6. Which sources cited would you not rely on, and why?

Be blunt. I'd rather find the problems now.
```

---

## Facilitator notes

**Tool variance on file output.** Some assistants generate a Word file directly; others can only produce text. Check what each group's tool does before the session, and have the markdown fallback ready. Tables survive a copy-paste into Word. Generated charts generally don't.

**Visuals launder confidence.** A chart of unverified numbers is far more persuasive than the same numbers in a sentence — the formatting reads as authority. This is why every visual carries its sources, and why mixed sourced/estimated tables have to mark which cells are which. Worth saying out loud; it's the most under-appreciated risk in AI-assisted research.

**Why structure comes second.** Deciding sections upfront turns research into template-filling. Asking after means the note reflects what was actually found — including discovering that an expected section has nothing in it.

**"Do not harden anything" is the critical line.** The most common synthesis failure is quiet promotion: something hedged in exchange six appears as flat fact in the note. Nobody notices, because the note reads well.

**Why the fresh-eyes pass needs a new conversation.** A model is committed to what it already said. In-thread self-critique produces polite, minor suggestions. With no context and no attachment, the same model will tell you a claim is unsupported.

**Be honest about what step 3 can't do.** It has no access to the sources, so it can tell you a claim is unsupported — not whether it's wrong. Learners will conflate those.
