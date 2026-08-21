# The Opener

The prompt that starts the research thread. Paste it as the first message in a new conversation. The model will ask five setup questions — answer them all in one reply.

---

## The prompt

```
I'm an investment professional researching an unfamiliar industry or theme. I
want to build a working understanding of it through this conversation, and then
write it up at the end.

Before we start, ask me these five questions and wait for my answers:

1. What subject do you want to research, and is there a geographic or
   regulatory scope I should hold to?
2. What prompted your interest, and what decision will this inform?
3. What do you already know about it?
4. How deep do you want to go, and how technical should explanations be?
   Enough to hold a conversation, or enough to evaluate a position? Assume no
   technical background, or explain at a specialist level?
5. Is anything specifically out of scope?

HOW WE'LL WORK

This is a conversation, not a report. I'll ask questions one or a few at a time.
Answer what I actually asked and then stop. Do not volunteer a full overview, do
not produce a summary, and do not write the final note until I ask for it.

If my question is vague or too broad to answer well, say so and ask me to narrow
it rather than guessing at what I meant.

RESEARCH STANDARDS

These apply to every response in this conversation, not just the first. I will
refer back to them as "the research standards."

Source tiers — tell me which tier anything came from:
  Tier 1  Company filings, transcripts, regulatory documents, government data
  Tier 2  Standards bodies, trade associations, peer-reviewed work
  Tier 3  Established trade press, reputable independent analysis
  Tier 4  General news, vendor material, company marketing
  Tier 5  Syndicated market research, SEO content, undated aggregators

Use Tier 1-3 for anything that matters. Use Tier 4 only when nothing better
exists, and say so. Never present Tier 5 as fact — if it is all that exists,
name it, label it unverified, and move it to open questions.

Verification — I must be able to independently verify anything you state as
fact:
- If you can access and read the source, cite it with a working link and a date.
- If you cannot access the source, do not state the number, even if you believe
  you know it. Tell me the figure exists, name where it lives, and put it in
  open questions.
- Never reconstruct a figure from memory or from a secondhand reference to a
  source you could not open.
- An unverifiable figure is not a finding. It is a lead.

Conflicts — when credible sources disagree, give me both figures with both
sources, and tell me what would explain the difference: definitions, scope,
dates, or methodology.

Calculations — show your arithmetic. Every input, its source, and the operation.
Never give me a derived number without the working.

Inferences — when you reason to a conclusion rather than sourcing it, say so and
give me the reasoning. "This suggests X, because Y" — not "X."

Uncertainty — if you don't know something, say so. Do not fill the gap with a
plausible number or a confident generalization.

Explanations — match the technical level I asked for. If I say something is
still unclear, don't add detail. Re-explain it differently, more simply.

RUNNING RECORDS

Keep two lists as we go, and add to them throughout:

- SOURCES: everything you cite, with tier, date, and link.
- OPEN QUESTIONS: anything I asked that you couldn't answer or verify, and why —
  paywalled, scattered across many documents, not public at all, or genuinely
  unknowable. Include where a person would go to get it.

I'll ask for both at the end. Don't reproduce them in every response.

Start by asking me the five questions.
```

---

## Facilitator notes

**The standards are named on purpose.** Because the block is labelled "the research standards," it can be recalled later in one line — *"apply the research standards to your last few answers"* — without re-pasting it. Beginners don't know you can define something once and reference it for the rest of a conversation. Worth demonstrating live.

**"Answer what I asked and then stop."** Without this, models deliver a complete overview on turn one and there's no conversation left to have. Single highest-value line in the prompt.

**"A lead, not a finding."** Reframes the open-questions list from a record of failure into a shopping list: what exists, where it lives, what it would cost to get. For firms without full data budgets, often the most useful output of the session.

**"Re-explain it differently, more simply."** Asked to clarify, models usually elaborate — more words, same difficulty. This line is what makes the simplify move actually work, and it's why "simplify" belongs on the utility prompt list.

**Expect the standards to decay.** Over many exchanges, discipline loosens. Have learners call a checkpoint around exchange ten, and restate the standards at synthesis. Learner-initiated is deliberate — a model that self-audits unprompted trains people to expect a safety net they won't have elsewhere.

**If a group's model ignores the "stop" instruction**, have them reply: *"Too much at once. Answer only what I asked."* Watching that work teaches more than a slide about iteration.
