# AI for Equity Research — Industry Analysis Module
## Content Inventory (unconstrained by time)

Audience: professional investors, limited AI sophistication. Delivery: live cohort, project work independently or in small groups, chat + web search.

---

## PART 1 — What an Industry Analysis Is (no AI content)

### 1.1 Definition and boundaries

- An assessment of the **structure and economics of a competitive arena**, not of a company and not of a market's size.
- Distinguish from adjacent artifacts it gets confused with:
  - Company initiation / single-name thesis
  - TAM or market-sizing study
  - Thematic or macro note
  - Sector strategy piece
  - Consultant-style "market report" (the syndicated genre)
- Why the distinction matters: each has a different burden of proof and a different reader.

### 1.2 Uses and motivations

- Getting up to speed on an unfamiliar vertical quickly and defensibly
- Framing a single-name thesis — you cannot underwrite durable returns without knowing whether industry structure permits them
- **Separating structure from execution**: is this company's margin profile skill, or is it the industry? Arguably the single highest-value output.
- Screening: identifying where to hunt rather than what to buy
- Understanding cross-cycle behavior — what happens to this arena in a downturn
- Preparing for expert calls and management meetings
- Identifying second- and third-order beneficiaries
- IC memos, PM communication, client-facing work
- Private-market diligence (adjacent audience, similar artifact)
- Personal: building durable knowledge capital that compounds across names

### 1.3 What goes into a solid one

Roughly in order of how often each is skipped:

1. **Scope definition** — what is in, what is out, and why. Most under-done step in practice.
2. Value chain map, and **where the profit pools actually sit** (rarely evenly distributed)
3. Market structure — concentration, share stability over time, entry and exit history
4. Unit economics of a representative participant
5. Demand drivers and their real elasticity; cyclical vs. secular decomposition
6. Supply side — capacity, lead times, capital intensity, cost to add a unit
7. Basis of competition — price, service, technology, distribution, regulation, switching costs
8. Bargaining power upstream and downstream
9. Cost curve and identity of the marginal producer
10. Regulatory and policy exposure
11. Technology and disruption vectors
12. **Historical returns on capital across a full cycle** — the empirical test of every structural claim above
13. Key debates: what the market disagrees about, and where consensus is
14. Monitorables and KPIs, with sources
15. What would change our mind

### 1.4 Marks of a good one vs. a mediocre one

- Has a point of view; is falsifiable
- States its boundaries
- Distinguishes structural returns from operating skill
- Quantifies where quantification is possible, and says so where it isn't
- Identifies the crux rather than covering everything evenly
- Is explicit about what remains unknown
- Mediocre version: a well-formatted encyclopedia entry with no argument in it

### 1.5 How analyses differ *industry to industry*

The framework that leads should follow the structure:

- Commodity vs. branded → cost curve leads
- Regulated (utilities, healthcare, financials) → regulatory regime leads
- Capital-intensive vs. asset-light → capacity cycle leads
- Fragmented vs. consolidated → consolidation math and roll-up economics lead
- Local/regional vs. global → density and route economics lead
- B2B recurring vs. project/backlog → visibility and backlog quality lead
- Platform/network → adoption and switching dynamics lead

Teaching point: Porter's Five Forces is a completeness checklist, not an analysis. It tells you what not to forget; it does not tell you what matters most here.

### 1.6 How analyses differ *analyst to analyst*

- Mandate: long-only, long-short, credit, growth equity, private markets — each cares about different tails
- Time horizon
- What the reader already knows
- House style, length norms, format conventions
- Degree of quantification
- Which question the analyst considers the crux

This section is the natural hinge into the AI content: **analyses differ because judgment differs, and judgment is the thing that has to be supplied to the tool.**

---

## PART 2 — Where AI Fits in the Workflow

### 2.1 Genuine strengths

- Breadth-first scoping of unfamiliar territory
- Translating industry jargon and decoding vocabulary
- Drafting a first-pass value chain
- Synthesizing long documents — transcripts, filings, regulatory dockets
- **Generating disconfirming views on demand** — bear case, short thesis, what consensus has wrong
- Drafting expert-call question lists
- Restructuring and reformatting the same content for different readers
- First-draft prose
- Stress-testing the analyst's own logic
- Rapid comparison across many participants at shallow depth

### 2.2 Capabilities available in a chat + search environment

- Web search
- File upload (filings, transcripts, PDFs)
- Persistent project context
- Deep research / long-running research modes
- Document and artifact generation
- Custom instructions and reusable briefs

Note on agents and agentic workflows: worth framing as direction of travel, but keep it brief — this cohort can't exercise it the same afternoon.

### 2.3 Where it is weak or fails

- **Source taste** — treats a content-farm market-sizing page as equivalent to a 10-K
- Cites real sources that don't actually support the claim made
- Presents stale data with current-sounding confidence
- Spurious precision — a fabricated number is more dangerous than an admitted gap
- **Regression to consensus** — averages the internet, which is the opposite of edge
- Sycophancy — will validate the framing it was handed
- Silent scope drift over a long session
- Category errors on industry boundaries
- Cannot weight materiality — treats a 3% issue and a 40% issue as equally worth a paragraph
- No access to proprietary data, private company economics, or the analyst's own channel checks
- Uniform confident tone regardless of actual confidence

### 2.4 Where the human necessarily fills the gap

Map each weakness above to the corresponding human contribution. This is the substance of Part 3.

---

## PART 3 — The Analyst's Role

- **Set the goal.** What decision does this support?
- **Define scope**, including explicit exclusions
- **Encode judgment in the brief** — audience, purpose, depth, length, technicality, structure, what to assume known, what the crux is
- **Supply what the model cannot have** — proprietary knowledge, channel checks, relationships, house view, prior work
- **Direct the sequence** — decomposed staged prompting beats one mega-prompt
- **Interrogate the output** rather than accept it
- **Verify** — the QA system in Part 5
- **Own the final product** — signature, accountability, career risk

### 3.1 The central thesis of the module

Anyone can type a prompt. What separates a practitioner from an amateur is:

1. Knowing what a good industry analysis is **independent of any tool**
2. Understanding precisely where the tool is strong and where it fails
3. Knowing what their own domain knowledge contributes that cannot be prompted for

The tool is close to a commodity. The brief is not. Edge lives in the brief.

### 3.2 The customization argument

Generic prompt → generic output → identical to what every other user got → zero differentiation.

Dimensions the analyst controls and should consciously decide:

- Audience and their prior knowledge
- Decision the piece supports
- Length
- Depth and technicality
- Scope boundaries and explicit exclusions
- Structure and section order
- Emphasis — what gets 3 pages, what gets 3 lines
- Tone and house style
- What to assume known and skip
- Output format
- Which tension the piece must resolve

---

## PART 4 — Failure Modes in Practice

Content for the source-audit exercise:

- **Source hierarchy** — primary filings and regulatory documents → company disclosure → trade press → sell-side → syndicated market research → SEO content farm
- The syndicated market-research trap: press releases advertising a $12,000 report, cited as if they were data
- Circular sourcing — three "sources" all tracing to one original
- Date opacity — figures with no vintage
- Unit and definitional mismatch across sources
- Geographic scope mismatch
- The four-way check on any number: **Does the link open? Does it contain the number? Is it primary or syndicated? What year is it?**

---

## PART 5 — Quality Assurance Systems

Make this an artifact, not a discussion.

- Traceability standard: every figure in the final output maps to a named, dated source
- Tiered verification: which claims require primary sourcing vs. which can carry a lower standard
- Adversarial second pass in a fresh session with no context contamination
- Explicit bear-case requirement before sign-off
- Stated scope boundaries in the document itself
- Confidence labeling — high / medium / speculative
- Named human owner
- One-page sign-off checklist
- What never leaves the building unverified

---

## PART 6 — Project (staged rounds)

- **R0 — Generic prompt.** Everyone types "give me an industry analysis of X." Observe the sameness across the room.
- **R1 — Write the brief.** Rebuild with deliberate decisions. Compare to R0.
- **R2 — Interrogate.** Bear case, short thesis, consensus error, expert-call questions.
- **R3 — Source audit.** Three numeric claims, four-way check on each.
- **R4 — Ship.** One-page primer or expert-call question list.

Facilitator notes: run the whole exercise yourself the week prior on the exact industry; keep a shared doc open in R3 so groups post failures as they find them; hold one screenshot of a clean sourcing failure in reserve.

---

## Candidate cut list (for when time returns as a constraint)

- Part 1 in full → pre-read
- Agentic workflows → one slide, direction-of-travel only
- Industry-by-industry framework variation (1.5) → handout
- Sections 1.3 and 1.4 → condense to a single one-page reference
