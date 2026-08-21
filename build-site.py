#!/usr/bin/env python3
"""Build docs/index.html — the whole site, as one self-contained file.

  #/                       home: the two tracks
  #/prompts                the standalone prompt library
  #/NN                     one page per standalone prompt
  #/process                the four-stage guided workflow, with the diagram
  #/process/<stage>        opener / research loop / synthesis / evaluation

Prompt text is parsed out of /process and /prompts at build time, so the site
can never drift from the markdown it came from. Output lands in /docs because
that is one of the folders GitHub Pages will serve without any CI.

    python build-site.py
"""

import json
import os
import re

ROOT = os.path.dirname(os.path.abspath(__file__))
PROMPT_DIR = os.path.join(ROOT, "prompts")
PROCESS_DIR = os.path.join(ROOT, "process")
OUT_DIR = os.path.join(ROOT, "docs")
OUT = os.path.join(OUT_DIR, "index.html")


# ----------------------------------------------------------------- helpers

def read(path):
    return open(path, encoding="utf-8").read()


def esc(s):
    return (s.replace("&", "&amp;").replace("<", "&lt;")
             .replace(">", "&gt;").replace('"', "&quot;"))


def inline(s):
    """The small subset of markdown that actually appears in these files."""
    s = esc(s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<!\*)\*([^*\n]+)\*(?!\*)", r"<em>\1</em>", s)
    return s


def notes_from(text):
    """Parse a '## Facilitator notes' section into {lead, body} pairs."""
    m = re.search(r"^## Facilitator notes\n(.*)", text, re.S | re.M)
    if not m:
        return []
    out = []
    for para in re.split(r"\n\s*\n", m.group(1).strip()):
        para = " ".join(l.strip() for l in para.strip().splitlines())
        if not para:
            continue
        lead = re.match(r"\*\*(.+?)\*\*(.*)", para)
        if lead:
            out.append({"lead": inline(lead.group(1)),
                        "body": inline(lead.group(2).strip())})
        else:
            out.append({"lead": "", "body": inline(para)})
    return out


def fences(text):
    return [b.strip("\n") for b in re.findall(r"```\n(.*?)\n```", text, re.S)]


# ------------------------------------------------- the standalone prompts

# num -> (category key, when-to-use, fields, pairs-with)
META = {
    "01": ("market", "You have a theme and no company list yet. Usually the first move.",
           [("SUBJECT", "the industry, theme, or topic")], ["03", "15", "04"]),
    "02": ("market", "You need to know what good looks like in a sector before you can judge any single name.",
           [("SUBJECT", "the industry, theme, or topic")], ["03", "17"]),
    "03": ("financials", "You have a shortlist and want the operating numbers on one screen.",
           [("COMPANIES", "names or tickers, comma separated")], ["01", "15"]),
    "04": ("market", "You need to see where the margin pools and the chokepoints actually sit.",
           [("SUBJECT", "the industry, theme, or topic")], ["01", "16"]),
    "05": ("company", "First contact with a single name — oriented in one page before you go deeper.",
           [("COMPANY", "company name"), ("TICKER", "its ticker")], ["06", "07", "11"]),
    "06": ("company", "The company is diversified and the consolidated numbers hide what matters.",
           [("COMPANY", "company name")], ["05", "07"]),
    "07": ("company", "Revenue is growing and you need to know whether it was bought, priced, or earned.",
           [("COMPANY", "company name")], ["05", "08"]),
    "08": ("thesis", "You like the idea. Make the other side of it properly before you size anything.",
           [("COMPANY or SUBJECT", "the name or theme to argue against")], ["07", "12"]),
    "09": ("thesis", "A print is coming and you want to know what actually decides it.",
           [("COMPANY", "company name"), ("DATE", "the reporting date")], ["10", "05"]),
    "10": ("thesis", "You covered this once and have been away. Catch up without rereading everything.",
           [("COMPANY or SUBJECT", "the name or theme"), ("DATE", "how far back to look")], ["09", "05"]),
    "11": ("company", "Revenue quality depends on who is paying, and under what terms.",
           [("COMPANY", "company name")], ["07", "16"]),
    "12": ("thesis", "The economics here are set, capped, or subsidised by someone in government.",
           [("SUBJECT or COMPANY", "the theme or name")], ["08", "13"]),
    "13": ("market", "You are going to follow this space for a while and need a standing data diet.",
           [("SUBJECT", "the industry, theme, or topic")], ["02", "17"]),
    "14": ("company", "Execution risk is the thesis, or the team just changed.",
           [("COMPANY", "company name")], ["05", "08"]),
    "15": ("financials", "You know the businesses. Now find out what the market already pays for them.",
           [("COMPANIES", "names or tickers, comma separated")], ["03", "01"]),
    "16": ("company", "The bottleneck is upstream — inputs, capacity, or a single geography.",
           [("COMPANY or SUBJECT", "the name or theme")], ["04", "11"]),
    "17": ("market", "The filings are unreadable until you know the vocabulary.",
           [("SUBJECT", "the industry, theme, or topic")], ["02", "13"]),
    "18": ("thesis", "You have a macro or structural view and need the names that express it.",
           [("THESIS", "your view, stated in one sentence")], ["01", "08"]),
}

CATEGORIES = [
    ("market", "Market structure", "How the industry works, who is in it, and where to keep watching."),
    ("company", "Company analysis", "One name at a time — the business, its segments, its customers, its people."),
    ("financials", "Financials & valuation", "Named companies side by side, on the numbers and on the multiple."),
    ("thesis", "Thesis & risk", "Arguing the other side, tracking change, and turning a view into names."),
]

SOURCING = """Cite a source and date for every figure. Use company filings,
transcripts, regulatory documents, and government data first. Never present
syndicated market-research figures as fact. If you cannot open and read a
source, do not state the number — tell me where it lives instead. Leave cells
blank rather than filling them with guesses, and clearly mark anything that is
your estimate."""


def build_prompts():
    out = []
    for f in sorted(os.listdir(PROMPT_DIR)):
        if not re.match(r"^\d\d-", f):
            continue
        num = f[:2]
        text = read(os.path.join(PROMPT_DIR, f))
        title = re.search(r"^# (.+)$", text, re.M).group(1).strip()
        desc = re.search(r"^\*(.+)\*$", text, re.M).group(1).strip().rstrip(".")
        body = fences(text)[0]
        cat, when, fields, pairs = META[num]
        out.append({
            "id": num, "title": title, "desc": desc, "cat": cat, "when": when,
            "fields": [{"name": n, "note": d} for n, d in fields],
            "pairs": pairs, "body": body,
        })
    return out


# ------------------------------------------------------------- the process

STAGES = [
    ("setup", "01", "Set up the research",
     "Opener prompt, goals, standards",
     "One prompt, pasted as the first message. It sets the scope, the working style, and the "
     "sourcing standards — and names them, so you can recall them later in four words."),
    ("research", "02", "Run the research",
     "Ask, push back, verify",
     "A loop, not a step. Ask two or three questions, push back on the answer, verify what "
     "matters, repeat. Seventy-nine prompts to pull from, organised by what you are trying to learn."),
    ("synthesize", "03", "Synthesize",
     "Structure, then write the note",
     "Two prompts, in this order. Propose the structure first so the note reflects what the "
     "research actually found, then write it under the standards you set at the start."),
    ("evaluate", "04", "Evaluate",
     "Fresh eyes on the finished note",
     "One prompt, in a new conversation. A model is committed to what it already said — strip "
     "the context and the same model will tell you a claim is unsupported."),
]

PRINCIPLES = [
    ("The opener does the heavy lifting",
     "Standards get set once and named, so they can be recalled later in four words rather than re-pasted."),
    ("Stage 2 is a loop",
     "Ask two or three questions, push back on the answer, verify what matters, repeat. "
     "Treating research as one prompt and one answer is the habit this is designed to break."),
    ("Stage 4 needs a new conversation",
     "A model is committed to what it already said. Strip the context and the same model will "
     "tell you a claim is unsupported."),
]

# The research groups run in the order a researcher actually meets them.
# U sits last on purpose: those are moves you reach for mid-loop, not a topic
# you work through — but they are the twelve that transfer to every other
# conversation, which is why the group blurb says so.
GROUP_ORDER = ["A", "B", "C", "E", "K", "P", "V", "R", "S", "U"]

GROUP_BLURB = {
    "U": "Moves, not topics. Each one works on any answer, at any point, repeatedly — you reach "
         "for them mid-loop rather than working down the list. They sit last here because that is "
         "how you use them, not because they matter least: these twelve are the part that transfers "
         "to every research conversation you have after this one.",
}

# Appended to every research prompt. The opener's RESEARCH STANDARDS section ends
# with "I will refer back to them as 'the research standards'" — this is that
# reference, and it is deliberately identical on all 79 so nothing drifts.
RECALL = "Apply the research standards."

# code -> (label, the question a researcher is really asking here)
RESEARCH_META = {
    # ---- A. Understanding the subject
    "A1": ("What it is, and what it solves",
           "If you cannot state the problem this addresses in one sentence, nothing downstream — margins, moats, market size — will mean anything."),
    "A2": ("Where it sits on the curve",
           "A research-stage business and a commercially scaled one are valued on completely different things. Get the stage wrong and every comparison you make afterwards is wrong."),
    "A3": ("What changed recently",
           "Themes get attention because something moved — a cost curve, a rule, a shortage. If nothing moved, you are looking at a story rather than a change."),
    "A4": ("The timeline",
           "Today's structure is the residue of past decisions. The turning points are what explain why the incumbents are the incumbents."),
    "A5": ("The vocabulary",
           "You cannot read a filing or follow a call at speed while the jargon is still slowing you down. This is an early task, not a late one."),
    "A6": ("Common misconceptions",
           "The generalist consensus is what is already in the price. Knowing exactly where it is wrong is where the work pays for itself."),

    # ---- B. Value chain and structure
    "B1": ("Walk the chain",
           "Before you can ask who makes money, you need to know who does what — and who cannot function without whom."),
    "B2": ("The chain as a table",
           "Forcing the chain into columns exposes the steps you cannot actually describe. That gap is usually where the interesting question is."),
    "B3": ("Where the money accumulates",
           "Margin pools rarely sit where the volume is. This is the question that tells you which step of the chain is worth owning."),
    "B4": ("The chokepoints",
           "Pricing power is structural, not managerial. A step with few participants and no substitute is where the durable economics live."),
    "B5": ("Business models in play",
           "Two companies at the same step of the chain can be entirely different investments. Group them by how they earn, not by how big they are."),
    "B6": ("What it costs to compete",
           "Capital intensity and time-to-build are the real barriers to entry. They tell you how quickly competition can actually arrive."),
    "B7": ("Customers and contracts",
           "Contract length, pricing structure, and switching costs decide whether revenue is an annuity or a sales cycle you re-run every year."),
    "B8": ("External dependencies",
           "Every industry is hostage to something outside it. Name that now, before a shortage names it for you."),

    # ---- C. Finding the players
    "C1": ("Public companies with exposure",
           "The investable universe. Watch how many names turn out to have real exposure versus a paragraph in an investor deck."),
    "C2": ("Sort by purity of exposure",
           "A pure play and a conglomerate with a three-percent segment are not the same trade. The cutoff is an analytical decision — make it explicit."),
    "C3": ("Private companies",
           "If the best operators are private, the listed names may be what is left over. Funding rounds also date the capital cycle for you."),
    "C4": ("Exposure buried inside larger companies",
           "The most interesting exposure is often a division nobody breaks out. Finding it is how you get a name that screens miss."),
    "C5": ("Names against each chain step",
           "Mapping companies onto the chain from B1 shows which steps are crowded and which are surprisingly thin."),
    "C6": ("Picks and shovels",
           "The supplier often has better economics and less binary risk than the participant. Ask before you commit to the obvious names."),
    "C7": ("Announced but not yet material",
           "Announcements are cheap. Separating stated intent from committed capital is what keeps you out of narrative names."),
    "C8": ("Listed vehicles and funds",
           "If a fund already covers this, know what it holds — both as a shortcut and as a check on what the market thinks the universe is."),
    "C9": ("Concentration, and how it moved",
           "Five years of share data tells you whether this is consolidating toward pricing power or fragmenting toward commodity."),
    "C10": ("How much of it is private",
            "A field whose leaders are all private may simply not be investable yet. Better to establish that now than after the work."),

    # ---- E. Company and financial analysis
    "E1": ("Financial comparison table",
           "The first honest read on who is actually operating well, as opposed to who is talked about most."),
    "E2": ("Add returns",
           "Growth that does not clear the cost of capital destroys value. ROIC is also calculated differently by every source, so insist on seeing the inputs."),
    "E3": ("Profitable on this business specifically",
           "A profitable company can be running this particular line at a loss. If segment reporting will not let you tell, that is itself the finding."),
    "E4": ("Dispersion in profitability",
           "A wide spread means economics driven by something specific — scale, model, position. A narrow one means you are looking at a commodity."),
    "E5": ("Organic versus acquired",
           "Bought growth is a use of capital, not evidence of demand. This is the most common way a headline growth rate misleads."),
    "E6": ("Price versus volume",
           "Price-led growth and volume-led growth say opposite things about competitive position."),
    "E7": ("Evidence on pricing power",
           "Everyone claims pricing power. The only evidence is what happened to volume and share the last time prices went up."),
    "E8": ("Valuation table",
           "What the market already pays. The five-year range tells you whether today's multiple is a rerating or just the mean."),
    "E9": ("How growth is being financed",
           "Capital intensity plus funding structure determines who survives a slowdown and who raises equity at the bottom."),
    "E10": ("Balance sheet flexibility",
            "Every cyclical thesis eventually becomes a balance sheet question. Ask it before the cycle asks it for you."),
    "E11": ("Unit economics",
            "Consolidated financials hide whether the underlying unit works at all. One facility or one contract, fully sourced, is worth more than any group P&L."),
    "E12": ("How to read these financials",
            "Revenue recognition, capitalisation policy, and seasonality routinely make reported numbers mean something other than what they appear to."),

    # ---- K. KPIs and measurement
    "K1": ("The KPIs practitioners use",
           "Every industry is judged on two or three numbers that are not revenue and EPS. Find out which before you build a view on the wrong ones."),
    "K2": ("Who actually discloses them",
           "A metric nobody reports is not a metric you can track. Where it appears tells you how much work each quarter will be."),
    "K3": ("Current values across the leaders",
           "This becomes the benchmark you judge every new datapoint against. The blanks in the table are as informative as the numbers."),
    "K4": ("Definitions that do not match",
           "The most common analytical error in an unfamiliar sector is comparing two numbers that were never the same measurement."),
    "K5": ("Leading indicators",
           "Reported results are the last place a turn shows up. This is what you would have to watch to be early rather than merely confirmed."),
    "K6": ("A quarterly dashboard",
           "Turns the research into something maintainable. Five to eight items with sources and release dates is the difference between covering a theme and having read about it once."),

    # ---- P. People
    "P1": ("Who runs the leading companies",
           "In a young field execution risk usually is the thesis, and execution comes down to a small number of named people."),
    "P2": ("Whose work drives the field",
           "Technical fields have a handful of people whose decisions move the frontier. Knowing them tells you where the next capability comes from."),
    "P3": ("Who publishes substantively",
           "A short list of serious analysts is the fastest route to the arguments you have not thought of yet."),
    "P4": ("Who to follow",
           "Standing coverage. People who publish regularly and know the field firsthand cost less than any data subscription."),
    "P5": ("Who to hear from on an expert call",
           "By role rather than by name — this is how you turn an open questions list into an hour that is actually worth booking."),

    # ---- V. Visuals
    "V1": ("Value chain diagram",
           "A chain you can draw is a chain you understand. If the diagram comes out vague, so is your grasp of the industry."),
    "V2": ("Market map",
           "Groups the participants so the shape of the landscape — crowded here, empty there — is visible at a glance."),
    "V3": ("Financial comparison chart",
           "Bars make dispersion obvious in a way a table does not, and dispersion is exactly what you are looking for."),
    "V4": ("Margin versus growth",
           "The single most useful scatter in sector work. It shows at a glance who is buying growth with margin and who is not."),
    "V5": ("Milestone timeline",
           "Puts the pace of change on one line — useful for judging whether the story is accelerating or has quietly stalled."),
    "V6": ("KPI trend",
           "Levels can flatter; trajectories rarely do. Insist that missing periods appear as gaps rather than being interpolated away."),
    "V7": ("Exposure chart",
           "Makes purity of exposure visible, and forces every estimated percentage to be marked as an estimate."),
    "V8": ("Money-flow diagram",
           "Who pays whom, for what, at each step. The clearest single artefact for explaining an industry to somebody else."),

    # ---- R. Risk and trajectory
    "R1": ("Both five-year cases",
           "Forces the bear case to be argued properly rather than acknowledged in a sentence and moved past."),
    "R2": ("What would have to be true",
           "Reduces a broad thesis to a small number of testable conditions, and names the constraint that binds today."),
    "R3": ("The informed skeptic",
           "Somebody credible thinks this is wrong. Their argument is the one you need to be able to answer out loud."),
    "R4": ("Genuine disagreements",
           "Where informed people genuinely differ is where the return is. Everything else is already consensus."),
    "R5": ("Regulatory and policy exposure",
           "In many of these fields the government sets the price, the volume, or the permission to operate at all."),
    "R6": ("What could displace it",
           "Substitution kills more theses than competition does, and it rarely arrives from the incumbents you have been studying."),
    "R7": ("The mechanism of disappointment",
           "“It might not work” is not a risk. Naming the specific channel gives you something you can actually monitor."),
    "R8": ("Cyclicality and where we are",
           "Buying peak earnings on a trough multiple is the classic error. The last downturn is the evidence that stops you."),

    # ---- S. Sources and gaps
    "S1": ("Where to follow this",
           "Converts a one-off piece of research into standing coverage you can maintain without starting over."),
    "S2": ("What you would have to pay for",
           "Prices the gap. Sometimes the answer is one dataset; sometimes it is that this is not coverable on your budget."),
    "S3": ("The open questions list",
           "For most teams this is the single most useful output of the session: what exists, where it lives, and what it would cost to get."),
    "S4": ("The weakest claim",
           "Ask this before you write, not after. Whatever comes back is what a reader will attack first."),

    # ---- U. Utility moves
    "U1": ("", "If you cannot restate it simply, you do not have it yet. Reach for this the moment an answer sounds fluent but leaves you no clearer."),
    "U2": ("", "Asked to clarify, models usually add words at the same level of difficulty. This forces a different approach instead of more detail."),
    "U3": ("", "The default answer is the consensus one. This is the cheapest way to find out what the other side of the trade actually thinks."),
    "U4": ("", "Run this on any answer you are about to rely on. It separates what was read from what was recalled."),
    "U5": ("", "Discipline decays over a long thread. Calling the checkpoint yourself is the habit worth building, because nowhere else will do it for you."),
    "U6": ("", "Summaries are where errors hide. Asking for the mechanism is how you find out whether there is anything underneath."),
    "U7": ("", "Omission is the failure mode you cannot see. This asks for what a practitioner would have thought too obvious to mention."),
    "U8": ("", "An abstraction you cannot attach a name and a number to is usually not a fact yet."),
    "U9": ("", "Two terms used interchangeably nearly always hide a distinction that matters commercially."),
    "U10": ("", "The same facts read differently from the customer's side, or the regulator's. Cheapest way to surface the risk you are not seeing."),
    "U11": ("", "Keeps the research pointed at a decision rather than drifting toward completeness."),
    "U12": ("", "Calibration. It also tells you which additional work would actually change the answer."),
}


def build_research():
    """Parse the U/A/B/C/E/K/P/V/R/S library out of 02-research.md."""
    text = read(os.path.join(PROCESS_DIR, "02-research.md"))
    chunks = re.split(r"^## ", text, flags=re.M)[1:]
    groups = []
    visual_rules = ""

    for chunk in chunks:
        head, _, body = chunk.partition("\n")
        head = head.strip()
        if head.startswith("Facilitator"):
            continue
        m = re.match(r"^([A-Z]) — (.+)$", head)
        if not m:
            continue
        key, label = m.group(1), m.group(2).strip()

        # section intro: prose before the first item
        intro = ""
        pre = re.split(r"^\*\*", body, maxsplit=1, flags=re.M)[0].strip()
        pre = "\n".join(l for l in pre.splitlines() if not l.startswith("---"))
        if pre.strip():
            intro = inline(" ".join(l.strip() for l in pre.strip().splitlines() if l.strip()))
        intro = GROUP_BLURB.get(key, intro)

        items = []
        # form 1:  **U1 · Simplify**  +  a following "> ..." quote
        for mm in re.finditer(
                r"^\*\*(" + key + r"\d+)\s*·\s*(.+?)\*\*(.*?)\n((?:^>.*\n?)+)",
                body, re.M):
            quote = " ".join(l.lstrip("> ").strip() for l in mm.group(4).strip().splitlines())
            aside = mm.group(3).strip()
            items.append({
                "code": mm.group(1),
                "label": mm.group(2).strip(),
                "aside": inline(aside.strip("*() ")) if aside else "",
                "text": quote,
            })
        # form 2:  **A1** — one long line
        for mm in re.finditer(r"^\*\*(" + key + r"\d+)\*\*\s*—\s*(.+)$", body, re.M):
            items.append({"code": mm.group(1), "label": "", "aside": "", "text": mm.group(2).strip()})

        items.sort(key=lambda i: int(i["code"][1:]))

        # merge in the human-facing rationale and the standards recall line
        for it in items:
            meta = RESEARCH_META.get(it["code"])
            if not meta:
                raise SystemExit(f"missing RESEARCH_META entry for {it['code']}")
            lbl, why = meta
            if lbl:
                it["label"] = lbl
            it["why"] = why
            it["recall"] = RECALL
            it["copy"] = it["text"] + "\n\n" + RECALL

        rules = re.search(r"^\*\*Rules for every visual:\*\*\n((?:^>.*\n?)+)", body, re.M)
        if rules:
            visual_rules = " ".join(l.lstrip("> ").strip() for l in rules.group(1).strip().splitlines())

        groups.append({"key": key, "label": label, "intro": intro, "items": items})

    groups.sort(key=lambda g: GROUP_ORDER.index(g["key"]))

    return {
        "groups": groups,
        "visualRules": visual_rules,
        "lede": "The middle of the research thread, and the part that is a loop rather than a step. "
                "You will not use all of these — pick what your subject needs, ask two or three at a "
                "time, and follow what turns out to be interesting.",
        "sub": "Each prompt carries the question behind it, so you know why an analyst would ask it "
               "at this point. Each one also ends with the same four words — <em>apply the research "
               "standards</em> — pointing back at the RESEARCH STANDARDS section of the opener. "
               "That is the whole reason the opener names them: discipline decays over a long "
               "thread, and one line pulls it back without re-pasting anything. Every prompt is "
               "numbered so a group can compare notes — <em>we ran A3, B2, C4, E1.</em>",
        "notes": notes_from(text),
    }


def build_process():
    setup_md = read(os.path.join(PROCESS_DIR, "01-setup.md"))
    close_md = read(os.path.join(PROCESS_DIR, "03-synthesize-and-evaluate.md"))
    close_blocks = fences(close_md)
    close_notes = notes_from(close_md)

    return {
        "stages": [{"id": i, "n": n, "title": t, "sub": s, "blurb": b}
                   for i, n, t, s, b in STAGES],
        "principles": [{"lead": a, "body": b} for a, b in PRINCIPLES],
        "hub": {
            "lede": "A guided workflow for learning an unfamiliar industry, theme, or technology "
                    "from scratch. One long conversation, four stages, ending in a research note "
                    "with sources and open questions.",
            "note": "Use this when you need the whole picture. If you already know exactly what you "
                    "want, the standalone prompt library is the faster path.",
        },
        "setup": {
            "lede": "The prompt that starts the research thread. Paste it as the first message in a "
                    "new conversation. The model will ask five setup questions — answer them all in "
                    "one reply, then start asking your own.",
            "prompt": fences(setup_md)[0],
            "notes": notes_from(setup_md),
        },
        "research": build_research(),
        "synthesize": {
            "lede": "Two prompts, in this order. Both run inside the research thread, while the "
                    "context is still there.",
            "steps": [
                {"n": "Step 1", "title": "Propose the structure",
                 "note": "Ask this before asking for the note. Structure should follow what the "
                         "conversation actually produced, not a template decided in advance.",
                 "prompt": close_blocks[0],
                 "after": "Adjust what comes back. Cut sections, reorder, add. Then move on."},
                {"n": "Step 2", "title": "Write the note",
                 "note": "",
                 "prompt": close_blocks[1],
                 "after": "<strong>If your tool cannot create files:</strong> ask for the note in "
                          "markdown instead, then paste it into Word. Charts will not survive that "
                          "path — ask for tables, which do."},
            ],
            "notes": [n for n in close_notes if "fresh-eyes" not in n["lead"].lower()
                      and "step 3" not in n["lead"].lower()],
        },
        "evaluate": {
            "lede": "One prompt, and the only stage that does not run in the research thread.",
            "warning": "Open a new conversation. Upload or paste the finished note. This matters — "
                       "a model that produced the work will not criticise it honestly.",
            "prompt": close_blocks[2],
            "notes": [n for n in close_notes if "fresh-eyes" in n["lead"].lower()
                      or "step 3" in n["lead"].lower()],
        },
    }


def build_data():
    return {
        "prompts": build_prompts(),
        "categories": [{"key": k, "label": l, "blurb": b} for k, l, b in CATEGORIES],
        "sourcing": SOURCING,
        "process": build_process(),
    }


# ------------------------------------------------------------------ output

TEMPLATE = r"""<title>Industry Research Prompts</title>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Serif:wght@500;600&display=swap">

<style>
:root {
  --paper:      #f4f6f8;
  --card:       #ffffff;
  --ink:        #131a22;
  --ink-2:      #3d4a58;
  --muted:      #6a7887;
  --line:       #e0e6ec;
  --line-2:     #eef1f5;
  --accent:     #0e4f73;
  --accent-ink: #0a3b57;
  --accent-wash:#e6eef4;
  --code-bg:    #f7f9fa;
  --note-bg:    #fbfaf6;
  --note-line:  #e8e3d4;

  --c-market:     #0e4f73;
  --c-company:    #5b4b8a;
  --c-financials: #1c6b4f;
  --c-thesis:     #93502f;

  --serif: "IBM Plex Serif", Georgia, "Times New Roman", serif;
  --sans:  "IBM Plex Sans", -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif;
  --mono:  "IBM Plex Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;

  --wrap: 62rem;
  --r: 3px;
}

@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) {
    --paper:      #12161b;
    --card:       #191e25;
    --ink:        #e7ecf1;
    --ink-2:      #b9c3cd;
    --muted:      #8b97a4;
    --line:       #2a323b;
    --line-2:     #222a32;
    --accent:     #7ab8dc;
    --accent-ink: #a5d1ec;
    --accent-wash:#1c2a34;
    --code-bg:    #11161b;
    --note-bg:    #1d1c19;
    --note-line:  #3a352a;

    --c-market:     #7ab8dc;
    --c-company:    #b0a1de;
    --c-financials: #77c6a3;
    --c-thesis:     #dda183;
  }
}
:root[data-theme="dark"] {
  --paper:      #12161b;
  --card:       #191e25;
  --ink:        #e7ecf1;
  --ink-2:      #b9c3cd;
  --muted:      #8b97a4;
  --line:       #2a323b;
  --line-2:     #222a32;
  --accent:     #7ab8dc;
  --accent-ink: #a5d1ec;
  --accent-wash:#1c2a34;
  --code-bg:    #11161b;
  --note-bg:    #1d1c19;
  --note-line:  #3a352a;

  --c-market:     #7ab8dc;
  --c-company:    #b0a1de;
  --c-financials: #77c6a3;
  --c-thesis:     #dda183;
}

* { box-sizing: border-box; }

body {
  margin: 0;
  background: var(--paper);
  color: var(--ink);
  font-family: var(--sans);
  font-size: 16px;
  line-height: 1.6;
  -webkit-font-smoothing: antialiased;
}

a { color: var(--accent); text-decoration: none; }
a:hover { text-decoration: underline; text-underline-offset: 2px; }
:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; border-radius: 2px; }
code { font-family: var(--mono); font-size: .88em; }

.wrap { width: 100%; max-width: var(--wrap); margin: 0 auto; padding: 0 1.5rem; }

/* ---------- masthead ---------- */

.masthead { border-bottom: 1px solid var(--line); background: var(--card); }
.masthead .wrap {
  display: flex; flex-wrap: wrap; align-items: baseline; gap: .5rem 1.5rem;
  padding-top: 1.1rem; padding-bottom: 1.1rem;
}
.wordmark {
  font-family: var(--serif); font-weight: 600; font-size: 1.15rem;
  letter-spacing: -.01em; color: var(--ink);
}
.wordmark:hover { text-decoration: none; }
.nav { display: flex; gap: 1.25rem; margin-left: auto; }
.nav a {
  font-family: var(--mono); font-size: .72rem; font-weight: 500;
  letter-spacing: .1em; text-transform: uppercase; color: var(--muted);
  padding-bottom: .15rem; border-bottom: 2px solid transparent;
}
.nav a:hover { color: var(--ink); text-decoration: none; }
.nav a[aria-current="true"] { color: var(--ink); border-bottom-color: var(--accent); }

/* ---------- shared bits ---------- */

.eyebrow {
  font-family: var(--mono); font-size: .7rem; font-weight: 500;
  letter-spacing: .14em; text-transform: uppercase; color: var(--muted);
}

.chip {
  display: inline-block; font-family: var(--mono); font-size: .67rem; font-weight: 500;
  letter-spacing: .1em; text-transform: uppercase;
  padding: .22rem .5rem; border-radius: var(--r);
  border: 1px solid currentColor; white-space: nowrap;
}
.cat-market     { color: var(--c-market); }
.cat-company    { color: var(--c-company); }
.cat-financials { color: var(--c-financials); }
.cat-thesis     { color: var(--c-thesis); }

h1, h2, h3 { font-family: var(--serif); font-weight: 600; letter-spacing: -.015em; text-wrap: balance; margin: 0; }

.intro { padding: 3.25rem 0 2.5rem; }
.intro h1 { font-size: clamp(2rem, 1.3rem + 2.6vw, 3rem); line-height: 1.1; margin: .7rem 0 0; }
.lede { max-width: 40rem; margin: 1rem 0 0; font-size: 1.06rem; color: var(--ink-2); }
.sub { max-width: 40rem; margin: .8rem 0 0; font-size: .95rem; color: var(--muted); }

.steps {
  display: grid; grid-template-columns: repeat(auto-fit, minmax(13rem, 1fr));
  gap: 1px; margin: 2.25rem 0 0;
  background: var(--line); border: 1px solid var(--line); border-radius: var(--r);
  overflow: hidden;
}
.step { background: var(--card); padding: .95rem 1.1rem; }
.step b { display: block; font-weight: 600; font-size: .9rem; margin-bottom: .15rem; }
.step p { margin: 0; font-size: .84rem; color: var(--muted); line-height: 1.5; }

/* ---------- controls ---------- */

.controls {
  position: sticky; top: 0; z-index: 5;
  background: var(--paper); border-bottom: 1px solid var(--line);
  padding: .8rem 0;
}
.controls .wrap { display: flex; flex-wrap: wrap; gap: .6rem; align-items: center; }

.search {
  flex: 1 1 15rem; min-width: 0;
  font-family: var(--sans); font-size: .92rem; color: var(--ink);
  background: var(--card); border: 1px solid var(--line); border-radius: var(--r);
  padding: .5rem .7rem;
}
.search::placeholder { color: var(--muted); }

.filters { display: flex; flex-wrap: wrap; gap: .4rem; }
.filter {
  font-family: var(--mono); font-size: .7rem; font-weight: 500;
  letter-spacing: .08em; text-transform: uppercase;
  padding: .38rem .6rem; border-radius: var(--r);
  border: 1px solid var(--line); background: var(--card); color: var(--muted);
  cursor: pointer;
}
.filter:hover { color: var(--ink); border-color: var(--muted); }
.filter[aria-pressed="true"] { color: var(--card); background: var(--ink); border-color: var(--ink); }

/* ---------- index list ---------- */

.group { padding: 2.25rem 0 0; }
.group-head { display: flex; align-items: baseline; gap: .75rem; flex-wrap: wrap; margin-bottom: .9rem; }
.group-head h2 { font-size: 1.15rem; }
.group-head .key {
  font-family: var(--mono); font-size: .8rem; font-weight: 600; color: var(--accent);
}
.group-head p { margin: 0; font-size: .86rem; color: var(--muted); flex: 1 1 18rem; }

.rows { border: 1px solid var(--line); border-radius: var(--r); background: var(--card); overflow: hidden; }
.row {
  display: grid; grid-template-columns: 2.75rem 1fr auto; gap: 0 1rem;
  align-items: baseline; padding: .85rem 1.1rem;
  border-top: 1px solid var(--line-2); color: inherit;
}
.row:first-child { border-top: 0; }
.row:hover { background: var(--accent-wash); text-decoration: none; }
.row .num {
  font-family: var(--mono); font-size: .8rem; font-weight: 500;
  color: var(--muted); font-variant-numeric: tabular-nums;
}
.row .name { font-weight: 600; font-size: .97rem; }
.row .say { margin: .1rem 0 0; font-size: .87rem; color: var(--muted); line-height: 1.5; }
.row .slots { display: flex; gap: .3rem; flex-wrap: wrap; justify-content: flex-end; }
.slot {
  font-family: var(--mono); font-size: .68rem; color: var(--muted);
  background: var(--code-bg); border: 1px solid var(--line);
  border-radius: var(--r); padding: .1rem .35rem; white-space: nowrap;
}

.empty { padding: 2rem 1.1rem; color: var(--muted); font-size: .9rem; }

/* ---------- panels ---------- */

.panel {
  margin: 3rem 0 0; padding: 1.6rem;
  background: var(--card); border: 1px solid var(--line); border-radius: var(--r);
}
.panel h2 { font-size: 1.15rem; }
.panel > p { color: var(--ink-2); font-size: .94rem; max-width: 44rem; }
.panel ul { margin: .6rem 0 0; padding-left: 1.1rem; color: var(--ink-2); font-size: .92rem; }
.panel li { margin: .2rem 0; }
.panel ol { margin: .8rem 0 0; padding-left: 1.2rem; font-size: .94rem; color: var(--ink-2); }
.panel ol li { margin: .35rem 0; }

.notes {
  margin: 3rem 0 0; padding: 1.5rem 1.6rem;
  background: var(--note-bg); border: 1px solid var(--note-line); border-radius: var(--r);
}
.notes h2 { font-size: 1.05rem; }
.notes > p.hint { margin: .3rem 0 1rem; font-size: .86rem; color: var(--muted); }
.notes dl { margin: 0; }
.notes dt { font-weight: 600; font-size: .92rem; margin-top: .9rem; }
.notes dd { margin: .15rem 0 0; font-size: .91rem; color: var(--ink-2); }

.warn {
  margin: 1.5rem 0 0; padding: .9rem 1.1rem;
  border-left: 3px solid var(--accent); background: var(--accent-wash);
  border-radius: 0 var(--r) var(--r) 0; font-size: .93rem; color: var(--ink-2);
}

/* ---------- code block ---------- */

.block { margin: 1rem 0 0; border: 1px solid var(--line); border-radius: var(--r); overflow: hidden; }
.block-bar {
  display: flex; align-items: center; justify-content: space-between; gap: 1rem;
  padding: .45rem .6rem .45rem .8rem;
  background: var(--card); border-bottom: 1px solid var(--line);
}
.block-bar .eyebrow { font-size: .67rem; }
.copy {
  font-family: var(--mono); font-size: .72rem; font-weight: 500; letter-spacing: .04em;
  padding: .35rem .7rem; border-radius: var(--r); cursor: pointer;
  border: 1px solid var(--accent); background: transparent; color: var(--accent);
  white-space: nowrap;
}
.copy:hover { background: var(--accent); color: var(--card); }
.copy[data-done="1"] { background: var(--accent); color: var(--card); }
.copy.mini { font-size: .66rem; padding: .22rem .5rem; }
.block pre {
  margin: 0; padding: 1rem 1.1rem; overflow-x: auto;
  background: var(--code-bg); color: var(--ink);
  font-family: var(--mono); font-size: .82rem; line-height: 1.75;
  white-space: pre; tab-size: 2;
}
.block pre b { font-weight: 600; color: var(--accent-ink); }

/* ---------- prompt detail ---------- */

.back { display: inline-block; margin: 2rem 0 0; font-family: var(--mono); font-size: .72rem; letter-spacing: .08em; text-transform: uppercase; }
.detail-head { padding: 1rem 0 1.6rem; border-bottom: 1px solid var(--line); }
.detail-head .tags { display: flex; gap: .6rem; align-items: center; flex-wrap: wrap; }
.detail-head .tags .num { font-family: var(--mono); font-size: .72rem; letter-spacing: .1em; color: var(--muted); }
.detail-head h1 { font-size: clamp(1.7rem, 1.2rem + 1.8vw, 2.35rem); line-height: 1.15; margin: .6rem 0 0; }
.detail-head .say { margin: .5rem 0 0; font-size: 1.02rem; color: var(--ink-2); max-width: 42rem; }

.facts { display: grid; grid-template-columns: repeat(auto-fit, minmax(17rem, 1fr)); gap: 1.5rem; padding: 1.6rem 0 0; }
.fact h3, .pairs h3 { font-family: var(--mono); font-size: .7rem; font-weight: 500; letter-spacing: .14em; text-transform: uppercase; color: var(--muted); }
.fact p { margin: .5rem 0 0; font-size: .95rem; color: var(--ink-2); }
.fields { list-style: none; margin: .5rem 0 0; padding: 0; }
.fields li { display: flex; gap: .55rem; align-items: baseline; margin: .3rem 0; font-size: .9rem; color: var(--muted); }
.fields code {
  font-family: var(--mono); font-size: .78rem; color: var(--accent-ink);
  background: var(--accent-wash); border-radius: var(--r); padding: .1rem .35rem; white-space: nowrap;
}
.pairs { padding: 2rem 0 0; }

.stepnav {
  display: flex; justify-content: space-between; gap: 1rem; flex-wrap: wrap;
  margin: 2.5rem 0 0; padding-top: 1.25rem; border-top: 1px solid var(--line); font-size: .9rem;
}
.stepnav span { color: var(--muted); font-family: var(--mono); font-size: .7rem; letter-spacing: .1em; text-transform: uppercase; display: block; }

/* ---------- process diagram ---------- */

.diagram {
  margin: 2.5rem 0 0; padding: 1.25rem 0;
  background: var(--card); border: 1px solid var(--line); border-radius: var(--r);
  overflow-x: auto;
}
.diagram svg { display: block; min-width: 44rem; width: 100%; height: auto; }
.diagram a { cursor: pointer; }
.diagram a:hover .dg-box { fill: var(--accent-wash); stroke: var(--accent); }
.dg-box   { fill: var(--card); stroke: var(--line); stroke-width: 1; }
.dg-rail  { fill: var(--accent); opacity: .8; }
.dg-n     { font-family: var(--mono); font-size: 11px; font-weight: 600; letter-spacing: 1.4px; fill: var(--accent); }
.dg-t     { font-family: var(--serif); font-size: 15.5px; font-weight: 600; fill: var(--ink); }
.dg-s     { font-family: var(--sans); font-size: 12px; fill: var(--muted); }
.dg-arrow { stroke: var(--muted); stroke-width: 1.4; opacity: .7; fill: none; }
.dg-head  { stroke: var(--muted); stroke-width: 1.6; fill: none; stroke-linecap: round; stroke-linejoin: round; }
.dg-loop  { stroke: var(--accent); stroke-width: 1.2; fill: none; opacity: .55; }
.dg-tag   { font-family: var(--mono); font-size: 10.5px; letter-spacing: 1.2px; }
.dg-tag.on-accent { fill: var(--accent); }
.dg-tag.on-muted  { fill: var(--muted); }
.dg-break { stroke: var(--line); stroke-width: 1.4; stroke-dasharray: 4 4; }

/* ---------- home: the two tracks ---------- */

.tracks {
  display: grid; grid-template-columns: repeat(auto-fit, minmax(20rem, 1fr));
  gap: 1rem; margin: 2.5rem 0 0;
}
.track {
  display: flex; flex-direction: column; padding: 1.6rem 1.7rem; color: inherit;
  background: var(--card); border: 1px solid var(--line); border-left: 3px solid var(--accent);
  border-radius: 0 var(--r) var(--r) 0;
}
.track:hover { background: var(--accent-wash); text-decoration: none; }
.track .kicker {
  font-family: var(--mono); font-size: .68rem; font-weight: 500;
  letter-spacing: .12em; text-transform: uppercase; color: var(--muted);
}
.track h2 { font-size: 1.4rem; margin: .5rem 0 0; }
.track > p { margin: .6rem 0 0; font-size: .95rem; color: var(--ink-2); line-height: 1.6; }
.track dl { margin: 1.1rem 0 0; display: grid; grid-template-columns: max-content 1fr; gap: .3rem .8rem; }
.track dt {
  font-family: var(--mono); font-size: .68rem; letter-spacing: .1em;
  text-transform: uppercase; color: var(--muted); padding-top: .18rem;
}
.track dd { margin: 0; font-size: .88rem; color: var(--ink-2); }
.track .go {
  margin-top: 1.3rem; font-family: var(--mono); font-size: .72rem; font-weight: 500;
  letter-spacing: .1em; text-transform: uppercase; color: var(--accent);
}

.divider {
  display: flex; align-items: center; gap: 1rem; margin: 2.5rem 0 0;
  font-family: var(--mono); font-size: .68rem; letter-spacing: .12em;
  text-transform: uppercase; color: var(--muted);
}
.divider::before, .divider::after { content: ""; flex: 1; height: 1px; background: var(--line); }

/* ---------- process stage cards ---------- */

.stage-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(17rem, 1fr)); gap: 1rem; margin: 2.5rem 0 0; }
.stage-card {
  display: block; padding: 1.2rem 1.3rem; color: inherit;
  background: var(--card); border: 1px solid var(--line); border-radius: var(--r);
}
.stage-card:hover { border-color: var(--accent); text-decoration: none; }
.stage-card .n { font-family: var(--mono); font-size: .72rem; font-weight: 600; letter-spacing: .1em; color: var(--accent); }
.stage-card h3 { font-size: 1.05rem; margin: .35rem 0 0; }
.stage-card p { margin: .4rem 0 0; font-size: .89rem; color: var(--muted); line-height: 1.55; }

/* ---------- research library rows ---------- */

.pgroup { padding: 2.25rem 0 0; }
.prow {
  display: grid; grid-template-columns: 3.2rem 1fr auto; gap: .35rem 1rem;
  align-items: baseline; padding: 1.1rem 1.1rem; border-top: 1px solid var(--line-2);
}
.prow:first-child { border-top: 0; }
.prow .code { font-family: var(--mono); font-size: .78rem; font-weight: 600; color: var(--accent); }
.prow .lbl { font-weight: 600; font-size: .95rem; }
.prow .lbl .aside { font-weight: 400; color: var(--muted); font-size: .85rem; }
.prow .why {
  margin: .25rem 0 .65rem; font-size: .88rem; line-height: 1.55; color: var(--muted);
  max-width: 46rem;
}
.ptext {
  background: var(--code-bg); border: 1px solid var(--line);
  border-left: 2px solid var(--accent); border-radius: 0 var(--r) var(--r) 0;
  padding: .7rem .85rem; font-size: .9rem; line-height: 1.6; color: var(--ink);
}
.ptext .recall {
  display: block; margin-top: .6rem; padding-top: .55rem;
  border-top: 1px dashed var(--line); color: var(--muted); font-size: .84rem;
}
.ptext .recall::before { content: "\21b3\00a0"; color: var(--accent); }

footer { margin-top: 4rem; border-top: 1px solid var(--line); background: var(--card); }
footer .wrap { padding: 1.5rem 0; font-size: .84rem; color: var(--muted); display: flex; flex-wrap: wrap; gap: .5rem 1.5rem; }

.pagepad { padding-bottom: 4rem; }

@media (prefers-reduced-motion: reduce) { * { animation: none !important; transition: none !important; } }

@media (max-width: 640px) {
  .row { grid-template-columns: 2.25rem 1fr; }
  .row .slots { grid-column: 2; justify-content: flex-start; margin-top: .4rem; }
  .prow { grid-template-columns: 2.75rem 1fr; }
  .prow .copy { grid-column: 2; justify-self: start; margin-top: .4rem; }
}
</style>

<div class="masthead">
  <div class="wrap">
    <a class="wordmark" href="#/">Industry Research Prompts</a>
    <nav class="nav">
      <a href="#/process" data-nav="process">The process</a>
      <a href="#/prompts" data-nav="prompts">Prompt library</a>
    </nav>
  </div>
</div>

<main id="app"></main>

<footer><div class="wrap">
  <span>Two things live here, and they do not mix.</span>
  <span>The process teaches a method; the prompts are what you reach for once you have it.</span>
</div></footer>

<script type="application/json" id="data">__DATA__</script>
<script>
(function () {
  var DATA = JSON.parse(document.getElementById('data').textContent);
  var P = DATA.prompts;
  var CATS = DATA.categories;
  var PR = DATA.process;
  var app = document.getElementById('app');

  var catLabel = {};
  CATS.forEach(function (c) { catLabel[c.key] = c.label; });

  var stageById = {};
  PR.stages.forEach(function (s) { stageById[s.id] = s; });

  var state = { q: '', cat: 'all', rq: '', rg: 'all' };
  var COPY = [];

  function esc(s) {
    return String(s).replace(/[&<>"]/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c];
    });
  }

  // Bold the [BRACKETS] so the things you must fill in are visible at a glance.
  function markSlots(s) {
    return esc(s).replace(/\[[^\]\n]+\]/g, function (m) { return '<b>' + m + '</b>'; });
  }

  function byId(id) {
    for (var i = 0; i < P.length; i++) { if (P[i].id === id) return P[i]; }
    return null;
  }

  function block(text, label) {
    return '<div class="block">' +
      '<div class="block-bar"><span class="eyebrow">' + esc(label) + '</span>' +
      '<button class="copy" type="button">Copy</button></div>' +
      '<pre>' + markSlots(text) + '</pre></div>';
  }

  function miniCopy(text) {
    COPY.push(text);
    return '<button class="copy mini" type="button" data-copy="' + (COPY.length - 1) + '">Copy</button>';
  }

  function flash(btn) {
    btn.textContent = 'Copied';
    btn.setAttribute('data-done', '1');
    setTimeout(function () { btn.textContent = 'Copy'; btn.removeAttribute('data-done'); }, 1600);
  }

  function put(text, btn) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(function () { flash(btn); },
        function () { fallback(text, btn); });
    } else { fallback(text, btn); }
  }

  function fallback(text, btn) {
    var ta = document.createElement('textarea');
    ta.value = text;
    ta.style.cssText = 'position:fixed;top:-1000px;left:-1000px;';
    document.body.appendChild(ta);
    ta.select();
    try { document.execCommand('copy'); flash(btn); } catch (e) { /* no clipboard available */ }
    document.body.removeChild(ta);
  }

  function wireCopy(root) {
    root.querySelectorAll('.copy').forEach(function (btn) {
      btn.addEventListener('click', function () {
        var idx = btn.getAttribute('data-copy');
        if (idx !== null) { put(COPY[+idx], btn); return; }
        put(btn.closest('.block').querySelector('pre').innerText, btn);
      });
    });
  }

  function notesHTML(notes, hint) {
    if (!notes || !notes.length) return '';
    return '<section class="notes"><h2>Facilitator notes</h2>' +
      '<p class="hint">' + esc(hint) + '</p><dl>' +
      notes.map(function (n) {
        return (n.lead ? '<dt>' + n.lead + '</dt>' : '') + '<dd>' + n.body + '</dd>';
      }).join('') + '</dl></section>';
  }

  function setNav(which) {
    document.querySelectorAll('.nav a').forEach(function (a) {
      a.setAttribute('aria-current', String(a.dataset.nav === which));
    });
  }

  /* ================= home ================= */

  function renderHome() {
    setNav('home');
    var nResearch = PR.research.groups.reduce(function (n, g) { return n + g.items.length; }, 0);

    app.innerHTML =
      '<section class="intro"><div class="wrap">' +
        '<div class="eyebrow">Industry &amp; thematic research</div>' +
        '<h1>Two ways in.<br>Same standards underneath.</h1>' +
        '<p class="lede">Using AI to research an industry, theme, or topic: how it works, how the ' +
        'participants make money, the trends and risks that matter, and which companies give you ' +
        'exposure. Built for analysts and investors; assumes no AI experience.</p>' +

        '<div class="tracks">' +
          '<a class="track" href="#/process">' +
            '<div class="kicker">Guided workflow</div>' +
            '<h2>The process</h2>' +
            '<p>Learning an unfamiliar area from scratch. Four stages in one long conversation, ' +
            'ending in a research note you can defend.</p>' +
            '<dl>' +
              '<dt>Use it when</dt><dd>You need the whole picture and do not yet know what to ask.</dd>' +
              '<dt>Shape</dt><dd>4 stages &middot; ' + nResearch + ' research prompts to pull from</dd>' +
              '<dt>Output</dt><dd>A sourced note, an open-questions list, and a method you keep</dd>' +
            '</dl>' +
            '<div class="go">Start the process &rarr;</div>' +
          '</a>' +
          '<a class="track" href="#/prompts">' +
            '<div class="kicker">Standalone prompts</div>' +
            '<h2>The prompt library</h2>' +
            '<p>You already know what you want. One task, one prompt, its sourcing standard built ' +
            'in — no setup conversation and no prior context.</p>' +
            '<dl>' +
              '<dt>Use it when</dt><dd>You know exactly the question and want an answer now.</dd>' +
              '<dt>Shape</dt><dd>' + P.length + ' prompts &middot; drop-in, and they stack</dd>' +
              '<dt>Output</dt><dd>A table, a profile, or an argument you can check</dd>' +
            '</dl>' +
            '<div class="go">Browse the prompts &rarr;</div>' +
          '</a>' +
        '</div>' +

        '<div class="divider">Do not mix them</div>' +
        '<p class="sub" style="margin-top:1rem">The process teaches a method; the prompts are what ' +
        'you reach for once you have it. Running a standalone prompt inside a process thread just ' +
        're-states standards the opener already set.</p>' +
      '</div></section>' +

      '<div class="wrap pagepad">' +
        '<section class="panel"><h2>The standard underneath both</h2>' +
        '<p>Every prompt here carries the same sourcing discipline. It is the part worth copying ' +
        'into prompts you write yourself.</p>' +
        block(DATA.sourcing, 'Sourcing block') +
        '<ul>' +
          '<li>Cite a source and date for every figure</li>' +
          '<li>Prefer filings, transcripts, regulatory documents, government data</li>' +
          '<li>Never treat syndicated market research as fact</li>' +
          '<li>If you cannot open and read the source, say where it lives instead of stating the number</li>' +
          '<li>Leave cells blank rather than filling them with guesses</li>' +
          '<li>An unverifiable figure is a lead, not a finding</li>' +
        '</ul></section>' +
      '</div>';

    wireCopy(app);
  }

  /* ================= prompt library ================= */

  function rowHTML(p) {
    return '<a class="row" href="#/' + p.id + '">' +
      '<div class="num">' + p.id + '</div>' +
      '<div><div class="name">' + esc(p.title) + '</div>' +
      '<p class="say">' + esc(p.desc) + '.</p></div>' +
      '<div class="slots">' + p.fields.map(function (f) {
        return '<span class="slot">[' + esc(f.name) + ']</span>';
      }).join('') + '</div></a>';
  }

  function matches(p) {
    if (state.cat !== 'all' && p.cat !== state.cat) return false;
    if (!state.q) return true;
    var hay = (p.id + ' ' + p.title + ' ' + p.desc + ' ' + p.when + ' ' + p.body).toLowerCase();
    return hay.indexOf(state.q.toLowerCase()) !== -1;
  }

  function renderList() {
    var host = document.getElementById('list');
    if (!host) return;
    var out = '', shown = 0;
    CATS.forEach(function (c) {
      var items = P.filter(function (p) { return p.cat === c.key && matches(p); });
      if (!items.length) return;
      shown += items.length;
      out += '<section class="group"><div class="group-head">' +
        '<h2>' + esc(c.label) + '</h2><p>' + esc(c.blurb) + '</p></div>' +
        '<div class="rows">' + items.map(rowHTML).join('') + '</div></section>';
    });
    host.innerHTML = shown ? out :
      '<section class="group"><div class="rows"><p class="empty">Nothing matches &ldquo;' +
      esc(state.q) + '&rdquo;. Try a company term, a metric, or clear the filter.</p></div></section>';
  }

  function renderIndex() {
    setNav('prompts');
    var demo = ['01', '03', '08'];
    app.innerHTML =
      '<section class="intro"><div class="wrap">' +
        '<div class="eyebrow">Standalone prompts &middot; no setup conversation</div>' +
        '<h1>Eighteen research tasks,<br>each one drop-in ready.</h1>' +
        '<p class="lede">Every prompt here carries its own sourcing standard, so it works cold — ' +
        'in any thread, with no prior context. Fill in the brackets, copy the block, run it.</p>' +
        '<p class="sub">Learning a subject from scratch instead? Start with ' +
        '<a href="#/process">the four-stage process</a>.</p>' +
        '<div class="steps">' +
          '<div class="step"><b>Pick one</b><p>Search or filter by what you are actually trying to learn.</p></div>' +
          '<div class="step"><b>Fill every bracket</b><p>An unfilled bracket returns a generic answer that looks specific.</p></div>' +
          '<div class="step"><b>Read the blanks</b><p>A table with no gaps is a warning sign. Real data has holes.</p></div>' +
          '<div class="step"><b>Open the citations</b><p>Anything you cannot open is a lead, not a finding.</p></div>' +
        '</div>' +
      '</div></section>' +

      '<div class="controls"><div class="wrap">' +
        '<input class="search" id="q" type="search" placeholder="Search prompts — press / to focus" ' +
        'value="' + esc(state.q) + '" aria-label="Search prompts">' +
        '<div class="filters" id="filters"></div>' +
      '</div></div>' +

      '<div class="wrap pagepad"><div id="list"></div>' +

        '<section class="panel"><h2>The standard underneath all of them</h2>' +
        '<p>Every prompt ends with the same sourcing block. It is the part worth copying into ' +
        'prompts you write yourself.</p>' +
        block(DATA.sourcing, 'Sourcing block') +
        '<ul>' +
          '<li>Prefer filings, transcripts, regulatory documents, government data</li>' +
          '<li>Never treat syndicated market research as fact</li>' +
          '<li>If you cannot open and read the source, say where it lives instead of stating the number</li>' +
          '<li>An unverifiable figure is a lead, not a finding</li>' +
        '</ul></section>' +

        '<section class="panel"><h2>A three-minute demo</h2>' +
        '<p>They stack. Run these three in one conversation, in order — the second and third ' +
        'feed off what the first returns.</p><ol>' +
        demo.map(function (id) {
          var p = byId(id);
          return '<li><a href="#/' + id + '">' + id + ' &middot; ' + esc(p.title) + '</a> — ' + esc(p.desc) + '.</li>';
        }).join('') +
        '</ol><p style="margin-top:1rem">Pick a subject with real disclosure behind it — data centre cooling, ' +
        'uranium enrichment, GLP-1 manufacturing — and the blanks in the output become the interesting ' +
        'part of the conversation.</p></section>' +

      '</div>';

    var filters = document.getElementById('filters');
    var opts = [{ key: 'all', label: 'All' }].concat(CATS);
    filters.innerHTML = opts.map(function (c) {
      return '<button class="filter" type="button" data-cat="' + c.key + '" aria-pressed="' +
        (state.cat === c.key) + '">' + esc(c.label) + '</button>';
    }).join('');
    filters.addEventListener('click', function (e) {
      var b = e.target.closest('.filter');
      if (!b) return;
      state.cat = b.dataset.cat;
      filters.querySelectorAll('.filter').forEach(function (x) {
        x.setAttribute('aria-pressed', String(x.dataset.cat === state.cat));
      });
      renderList();
    });

    var q = document.getElementById('q');
    q.addEventListener('input', function () { state.q = q.value; renderList(); });

    renderList();
    wireCopy(app);
  }

  function renderDetail(p) {
    setNav('prompts');
    var i = P.indexOf(p);
    var prev = P[i - 1], next = P[i + 1];

    app.innerHTML = '<div class="wrap pagepad">' +
      '<a class="back" href="#/prompts">&larr; All prompts</a>' +
      '<header class="detail-head">' +
        '<div class="tags"><span class="num">' + p.id + '</span>' +
        '<span class="chip cat-' + p.cat + '">' + esc(catLabel[p.cat]) + '</span></div>' +
        '<h1>' + esc(p.title) + '</h1>' +
        '<p class="say">' + esc(p.desc) + '.</p>' +
      '</header>' +
      '<div class="facts">' +
        '<div class="fact"><h3>When to use it</h3><p>' + esc(p.when) + '</p></div>' +
        '<div class="fact"><h3>Fill in before you send</h3><ul class="fields">' +
          p.fields.map(function (f) {
            return '<li><code>[' + esc(f.name) + ']</code><span>' + esc(f.note) + '</span></li>';
          }).join('') +
        '</ul></div>' +
      '</div>' +
      block(p.body, 'The prompt') +
      '<section class="pairs"><h3>Pairs with</h3><ul class="fields" style="margin-top:.6rem">' +
        p.pairs.map(function (id) {
          var q = byId(id);
          return '<li><a href="#/' + id + '">' + id + ' &middot; ' + esc(q.title) + '</a>' +
            '<span>— ' + esc(q.desc) + '.</span></li>';
        }).join('') +
      '</ul></section>' +
      '<nav class="stepnav">' +
        (prev ? '<a href="#/' + prev.id + '"><span>Previous</span>' + esc(prev.title) + '</a>' : '<div></div>') +
        (next ? '<a href="#/' + next.id + '" style="text-align:right"><span>Next</span>' + esc(next.title) + '</a>' : '<div></div>') +
      '</nav></div>';

    wireCopy(app);
  }

  /* ================= the process ================= */

  function diagram() {
    var boxes = [
      { x: 12,  id: 'setup' },
      { x: 252, id: 'research' },
      { x: 492, id: 'synthesize' },
      { x: 748, id: 'evaluate' }
    ];
    var W = 200, H = 104, Y = 86;

    var svg = '<svg viewBox="0 0 960 232" role="img" aria-labelledby="dgt dgd">' +
      '<title id="dgt">The four-stage research process</title>' +
      '<desc id="dgd">Set up the research, run the research as a repeating loop, synthesize into a ' +
      'note, then evaluate it in a new conversation.</desc>' +
      '<defs><marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5" markerHeight="5" ' +
      'orient="auto-start-reverse"><path class="dg-head" d="M1 1L9 5L1 9"/></marker></defs>';

    // stage 2 loops back on itself — that is the whole point of stage 2
    svg += '<path class="dg-loop" marker-end="url(#ar)" d="M ' + (boxes[1].x + W - 24) + ' ' + Y +
      ' C ' + (boxes[1].x + W - 24) + ' 40, ' + (boxes[1].x + 24) + ' 40, ' + (boxes[1].x + 24) + ' ' + Y + '"/>' +
      '<text class="dg-tag on-accent" x="' + (boxes[1].x + W / 2) + '" y="30" text-anchor="middle">' +
      'ASK &#183; PUSH BACK &#183; VERIFY &#183; REPEAT</text>';

    // stage 4 sits on the far side of a conversation boundary
    var bx = (boxes[2].x + W + boxes[3].x) / 2;
    svg += '<line class="dg-break" x1="' + bx + '" y1="58" x2="' + bx + '" y2="216"/>' +
      '<text class="dg-tag on-muted" x="' + bx + '" y="48" text-anchor="middle">NEW CONVERSATION</text>';

    boxes.forEach(function (b, i) {
      var s = PR.stages[i];
      if (i) {
        svg += '<line class="dg-arrow" x1="' + (boxes[i - 1].x + W + 8) + '" y1="' + (Y + H / 2) +
          '" x2="' + (b.x - 10) + '" y2="' + (Y + H / 2) + '" marker-end="url(#ar)"/>';
      }
      svg += '<a href="#/process/' + s.id + '">' +
        '<rect class="dg-box" x="' + b.x + '" y="' + Y + '" width="' + W + '" height="' + H + '" rx="3"/>' +
        '<rect class="dg-rail" x="' + b.x + '" y="' + Y + '" width="3" height="' + H + '"/>' +
        '<text class="dg-n" x="' + (b.x + 18) + '" y="' + (Y + 26) + '">' + s.n + '</text>' +
        '<text class="dg-t" x="' + (b.x + 18) + '" y="' + (Y + 54) + '">' + esc(s.title) + '</text>' +
        '<text class="dg-s" x="' + (b.x + 18) + '" y="' + (Y + 78) + '">' + esc(s.sub) + '</text>' +
        '</a>';
    });

    return '<div class="diagram">' + svg + '</svg></div>';
  }

  function renderProcessHub() {
    setNav('process');
    app.innerHTML =
      '<section class="intro"><div class="wrap">' +
        '<div class="eyebrow">Guided workflow &middot; one long conversation</div>' +
        '<h1>Four stages, from<br>nothing to a defensible note.</h1>' +
        '<p class="lede">' + esc(PR.hub.lede) + '</p>' +
        '<p class="sub">' + esc(PR.hub.note) + ' <a href="#/prompts">Go to the prompt library</a>.</p>' +
        diagram() +
      '</div></section>' +

      '<div class="wrap pagepad">' +
        '<div class="stage-grid">' +
          PR.stages.map(function (s) {
            return '<a class="stage-card" href="#/process/' + s.id + '">' +
              '<div class="n">' + s.n + '</div><h3>' + esc(s.title) + '</h3>' +
              '<p>' + esc(s.blurb) + '</p></a>';
          }).join('') +
        '</div>' +

        '<section class="panel"><h2>Three things that make it work</h2>' +
        '<dl style="margin:.8rem 0 0">' +
          PR.principles.map(function (p) {
            return '<dt style="font-weight:600;font-size:.95rem;margin-top:.9rem">' + esc(p.lead) + '</dt>' +
              '<dd style="margin:.15rem 0 0;font-size:.92rem;color:var(--ink-2)">' + esc(p.body) + '</dd>';
          }).join('') +
        '</dl></section>' +
      '</div>';
  }

  function stageHead(id) {
    var s = stageById[id];
    var i = PR.stages.indexOf(s);
    return { s: s, i: i, html:
      '<a class="back" href="#/process">&larr; The process</a>' +
      '<header class="detail-head">' +
        '<div class="tags"><span class="num">STAGE ' + s.n + '</span></div>' +
        '<h1>' + esc(s.title) + '</h1>' +
      '</header>' };
  }

  function stageFoot(i) {
    var prev = PR.stages[i - 1], next = PR.stages[i + 1];
    return '<nav class="stepnav">' +
      (prev ? '<a href="#/process/' + prev.id + '"><span>Previous stage</span>' + esc(prev.title) + '</a>' : '<div></div>') +
      (next ? '<a href="#/process/' + next.id + '" style="text-align:right"><span>Next stage</span>' + esc(next.title) + '</a>' : '<div></div>') +
      '</nav>';
  }

  function renderSetup() {
    setNav('process');
    var h = stageHead('setup');
    app.innerHTML = '<div class="wrap pagepad">' + h.html +
      '<p class="lede">' + esc(PR.setup.lede) + '</p>' +
      block(PR.setup.prompt, 'Paste this as the first message') +
      notesHTML(PR.setup.notes, 'What to point out if you are teaching this live.') +
      stageFoot(h.i) + '</div>';
    wireCopy(app);
  }

  function renderResearch() {
    setNav('process');
    var h = stageHead('research');
    app.innerHTML = '<div class="wrap">' + h.html +
      '<p class="lede">' + PR.research.lede + '</p>' +
      '<p class="sub">' + PR.research.sub + '</p></div>' +

      '<div class="controls"><div class="wrap">' +
        '<input class="search" id="rq" type="search" placeholder="Search the research prompts — press / to focus" ' +
        'value="' + esc(state.rq) + '" aria-label="Search research prompts">' +
        '<div class="filters" id="rfilters"></div>' +
      '</div></div>' +

      '<div class="wrap pagepad"><div id="rlist"></div>' +
        (PR.research.visualRules ?
          '<section class="panel"><h2>Rules for every visual</h2>' +
          '<p>A chart of unverified numbers reads as more authoritative than the same numbers in a ' +
          'sentence. Append this to any prompt in the V group.</p>' +
          block(PR.research.visualRules, 'Visual rules') + '</section>' : '') +
        notesHTML(PR.research.notes, 'What to point out if you are teaching this live.') +
        stageFoot(h.i) +
      '</div>';

    var rf = document.getElementById('rfilters');
    var opts = [{ key: 'all', label: 'All' }].concat(PR.research.groups.map(function (g) {
      return { key: g.key, label: g.key };
    }));
    rf.innerHTML = opts.map(function (o) {
      return '<button class="filter" type="button" data-g="' + o.key + '" aria-pressed="' +
        (state.rg === o.key) + '" title="' + esc(o.label) + '">' + esc(o.label) + '</button>';
    }).join('');
    rf.addEventListener('click', function (e) {
      var b = e.target.closest('.filter');
      if (!b) return;
      state.rg = b.dataset.g;
      rf.querySelectorAll('.filter').forEach(function (x) {
        x.setAttribute('aria-pressed', String(x.dataset.g === state.rg));
      });
      renderRList();
    });

    var rq = document.getElementById('rq');
    rq.addEventListener('input', function () { state.rq = rq.value; renderRList(); });

    renderRList();
  }

  function renderRList() {
    var host = document.getElementById('rlist');
    if (!host) return;
    COPY = [];
    var q = state.rq.toLowerCase(), out = '', shown = 0;

    PR.research.groups.forEach(function (g) {
      if (state.rg !== 'all' && g.key !== state.rg) return;
      var items = g.items.filter(function (it) {
        if (!q) return true;
        return (it.code + ' ' + it.label + ' ' + it.why + ' ' + it.text).toLowerCase().indexOf(q) !== -1;
      });
      if (!items.length) return;
      shown += items.length;
      out += '<section class="pgroup"><div class="group-head">' +
        '<span class="key">' + g.key + '</span><h2>' + esc(g.label) + '</h2>' +
        (g.intro ? '<p>' + g.intro + '</p>' : '') + '</div><div class="rows">' +
        items.map(function (it) {
          return '<div class="prow"><div class="code">' + esc(it.code) + '</div><div>' +
            (it.label ? '<div class="lbl">' + esc(it.label) +
              (it.aside ? ' <span class="aside">' + it.aside + '</span>' : '') + '</div>' : '') +
            '<p class="why">' + esc(it.why) + '</p>' +
            '<div class="ptext">' + esc(it.text) +
            '<span class="recall">' + esc(it.recall) + '</span></div></div>' +
            miniCopy(it.copy) + '</div>';
        }).join('') + '</div></section>';
    });

    host.innerHTML = shown ? out :
      '<section class="pgroup"><div class="rows"><p class="empty">Nothing matches &ldquo;' +
      esc(state.rq) + '&rdquo;.</p></div></section>';
    wireCopy(host);
  }

  function renderSynthesize() {
    setNav('process');
    var h = stageHead('synthesize');
    app.innerHTML = '<div class="wrap pagepad">' + h.html +
      '<p class="lede">' + esc(PR.synthesize.lede) + '</p>' +
      PR.synthesize.steps.map(function (st) {
        return '<section class="group"><div class="group-head">' +
          '<span class="key">' + esc(st.n) + '</span><h2>' + esc(st.title) + '</h2></div>' +
          (st.note ? '<p class="sub" style="margin-top:0">' + esc(st.note) + '</p>' : '') +
          block(st.prompt, st.title) +
          (st.after ? '<p class="sub">' + st.after + '</p>' : '') + '</section>';
      }).join('') +
      notesHTML(PR.synthesize.notes, 'What to point out if you are teaching this live.') +
      stageFoot(h.i) + '</div>';
    wireCopy(app);
  }

  function renderEvaluate() {
    setNav('process');
    var h = stageHead('evaluate');
    app.innerHTML = '<div class="wrap pagepad">' + h.html +
      '<p class="lede">' + esc(PR.evaluate.lede) + '</p>' +
      '<div class="warn">' + esc(PR.evaluate.warning) + '</div>' +
      block(PR.evaluate.prompt, 'Paste into a new conversation, with the note attached') +
      notesHTML(PR.evaluate.notes, 'What to point out if you are teaching this live.') +
      stageFoot(h.i) + '</div>';
    wireCopy(app);
  }

  /* ================= routing ================= */

  var STAGE_VIEW = {
    setup: renderSetup, research: renderResearch,
    synthesize: renderSynthesize, evaluate: renderEvaluate
  };

  function route() {
    var hash = location.hash || '#/';
    var m;

    if ((m = /^#\/process\/([a-z]+)$/.exec(hash)) && STAGE_VIEW[m[1]]) {
      document.title = stageById[m[1]].title + ' — The process';
      STAGE_VIEW[m[1]]();
    } else if (/^#\/process\/?$/.test(hash)) {
      document.title = 'The four-stage process — Industry Research Prompts';
      renderProcessHub();
    } else if ((m = /^#\/(\d\d)$/.exec(hash)) && byId(m[1])) {
      var p = byId(m[1]);
      document.title = p.id + ' · ' + p.title + ' — Industry Research Prompts';
      renderDetail(p);
    } else if (/^#\/prompts\/?$/.test(hash)) {
      document.title = 'The prompt library — Industry Research Prompts';
      renderIndex();
    } else {
      document.title = 'Industry Research Prompts';
      renderHome();
    }
    window.scrollTo(0, 0);
  }

  window.addEventListener('hashchange', route);

  document.addEventListener('keydown', function (e) {
    if (e.key === '/' && !/^(INPUT|TEXTAREA)$/.test(document.activeElement.tagName)) {
      var f = document.getElementById('q') || document.getElementById('rq');
      if (f) { e.preventDefault(); f.focus(); f.select(); }
    }
    if (e.key === 'Escape') {
      var h = location.hash;
      if (/^#\/process\/[a-z]+$/.test(h)) location.hash = '#/process';
      else if (/^#\/\d\d$/.test(h)) location.hash = '#/prompts';
      else if (h && h !== '#/') location.hash = '#/';
    }
  });

  route();
})();
</script>
"""


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    # tells GitHub Pages to serve the folder as-is rather than running Jekyll over it
    open(os.path.join(OUT_DIR, ".nojekyll"), "w").close()
    data = build_data()
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    html = TEMPLATE.replace("__DATA__", payload.replace("</", "<\\/"))
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(html)
    n = sum(len(g["items"]) for g in data["process"]["research"]["groups"])
    print(f"wrote {OUT} ({len(html):,} bytes)")
    print(f"  {len(data['prompts'])} standalone prompts")
    print(f"  {n} research prompts across "
          f"{len(data['process']['research']['groups'])} groups")


if __name__ == "__main__":
    main()
