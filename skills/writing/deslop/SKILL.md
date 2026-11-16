---
name: deslop
description: Quality gate that blocks AI-generated tells before they ship. Runs automatically as a hook on every file write (copy tells in prose, visual tells in HTML/CSS/JSX, both again on artifacts and Drive docs), and manually as a review with a slop-detector and a copy-humanizer agent. Use when copy, a doc, a deck, a landing page, or UI reads as machine-made, or before anything goes out.
version: 1.0.0
user-invocable: true
argument-hint: "[file or pasted content]"
license: MIT
---

# deslop

Catches the words, phrases, structures, and visual defaults that read as machine-written, and blocks them before they ship. It removes; it does not add voice. Pair it with a brand or voice model for that.

## How it runs

Two hooks run on every Write, Edit and MultiEdit, one on artifacts. Every hit blocks; there is no warn tier.

- `hooks/copy_slop_hook.py` reads prose files (`.md`, `.mdx`, `.txt`, `.html`) and the string literals of `.ts`, `.tsx`, `.js`, `.jsx`, `.py`.
- `hooks/design_slop_hook.py` reads `.html`, `.css`, `.scss`, `.tsx`, `.jsx`, `.vue`, `.svelte`.
- `hooks/artifact_slop_hook.py` pulls the body out of an `Artifact` publish or a Drive connector `create_file` / `update_file` and runs both hooks on it. Those writes never touch the local filesystem, so without it they skip the gate.
- `hooks/copy_slop_hook.py` also gates sends that never touch a file: email drafts and bodies, ticket and wiki comments, and chat-app messages (Discord, Telegram, Teams, iMessage). Chat gets a tells-only subset, since chat voice is lowercase and fragmented and the prose-shape checks misfire on it; email and comments get the full prose set. Wire it on the send tools in `settings.json`.
- `hooks/bash_doc_gate.py` runs on Bash. A deck or Doc built by a script and pushed over REST never passes a Write hook, so it blocks a Slides, Docs or Drive write (batchUpdate, upload, POST/PATCH/PUT, a `push*.py` or `push*.mjs` script) unless `scripts/deslop_check.py` passed on a document in the last 45 minutes. It also runs the prose checks on a heredoc that writes a `.md`, `.txt` or `.html`.
- `hooks/reply_slop_hook.py` scores every chat reply (Stop) with the chat checks and logs it to `~/.local/state/valley/reply-slop.jsonl`; the next prompt in that chat (UserPromptSubmit) is told what slipped. It never blocks, since the reply is already on screen. `reply_slop_hook.py report --days 7` gives the share of replies with a tell, for retro and the lab. Baseline 11-15: 9% of a week's replies, mostly em dashes.
- `scripts/deslop_check.py FILE...` checks any file from the command line (`.html` has its tags stripped, source files give their strings). `--chat -` reads a chat draft from stdin; wire it into whatever saves drafts. A document pass writes the stamp the Bash gate reads; a chat pass does not.

Bypass a session with `DISABLE_ANTI_SLOP_HOOK=1`. Exempt paths that repeat by design (ledgers, generated output, a vault's state files) with `DESLOP_SKIP_PATHS=_archive/,build/`. Hooks load at session start; a hook added mid-session protects the next session.

## House rules (off by default)

The default checks catch tells any reader would spot. One author's own taste (a spelling standard, banned words, a house font, voice notes) lives apart, in `$DESLOP_DATA/house-rules.md` (default `~/.claude/deslop-data`, outside this repo). When that file exists, or `DESLOP_HOUSE=1`, the hooks add the house checks: American spelling, Title Case headings, the named hard-ban words on sends, location pitches and paperwork lines, `<hr>`, heading underlines, `drop-shadow`, and Arial in `doc_audit.py`. Read the file, if present, before any review or rewrite, and apply it on top of this skill.

No house file yet: before the first rewrite or draft written as a person, build their voice from their own writing (recent chats, sent mail, documents they wrote themselves, lines they corrected) and save it there. Steps in `references/build-a-voice.md`. Never fall back on another author's voice.

Manual: `/deslop` or "run a slop check on this". For a full review use `agents/slop-detector.md`; for a rewrite use `agents/copy-humanizer.md`.

The hook is the floor, never the whole job. The reply hook scores chat after the fact, and no hook can tell whether a draft sounds like the author. So before anything goes external, sample the author's last sends in the target channel, shape the draft to match, then run the manual review. A draft that clears the hook but does not sound like the author still needs the rewrite.

## What the copy hook blocks

Every pattern is a regex in `copy_slop_hook.py`; the literal list, with fixes, is `references/copy-slop-dictionary.md`. By family:

- Throat-clearing openers and filler transitions at the start of a line.
- The not-just-X reframe and its cousins: the not-only-X-but-also-Y frame, negation ladders, either-or reductions, rhetorical-question pile-ups.
- Aspirational verbs (unlocking, harnessing, elevating, seamless anything, the revolution verb in every tense).
- Sycophancy, manufactured-candor openers, TikTok aphorisms, chatbot outros.
- Vague attribution (unnamed studies, experts, critics), puffery about legacies and pivotal moments, dead metaphors about needles, levers, and missing pieces.
- Weak copulas, wordy forms, empty "-ing" tails, false ranges, AI disclaimers, abstract jargon nouns.
- Tool remnants: citation tokens and tracking parameters leaked from the generating tool.
- Typography: em dashes (including HTML entities), curly quotes, middot separators, Title Case headings, bold as decoration, a period-terminated bold fragment used as a paragraph title.
- Explainer headings that gloss the artifact instead of naming the subject.
- Interface narration: a line that says what a screen is for or how to press a control. In JSX and templates it reads the raw source, since visible text sits outside quotes.
- Demo reassurance in UI files (JSX, TSX, HTML, Vue, Svelte): "No money moves", "Nothing you enter is sent", "No order reaches ...", "This is a sample flow", a visible "Demo:" note or "Demo controls" label.
- Over-explaining the obvious in any file: the demo-purposes disclaimer, the just-an-example line, the as-you-can-see aside, the not-production-code note, the keep-in-mind preface.
- Restatement: two adjacent sentences or bullets sharing 90 percent of their content words. Parallel lists with different values pass.
- Hyphenated-compound titles, three adjectives in a row, and the law of threes (three one-word sentences, or a sentence that closes on three single-word items).
- Hook-and-reveal rhythms: the elliptical setup (a two-word question as a drumroll, then the answer), the suspense-then-answer, the unneeded justifier before a point, the revelation hook (the thing nobody supposedly says), the big-reveal frame (what a thing supposedly is underneath), and overhype (claims of changing everything or starting a revolution).
- False choices: the opposing shutdown (you do not need X, you need Y), the philosophical reduction (X is not Y, it is Z), and the no-X-no-Y-just-Z slogan.
- Rhythm: a paragraph of four or more sentences all the same length; emoji used as bullets or line openers.
- Sentence-pair shapes (`hooks/shape_tells.py`, in files, drafts and chat): a denial flipped by a pronoun that repeats the denied verb, a label-colon antithesis (a "Today:" line answered by a "Next:" line), mirrored short clauses on the same two-word head, a run of three or more verbless number fragments, a two-beat number label before a colon, and a concession revealed with "they just".
- Density per 500 words: the tier-one AI vocabulary at more than one, the tier-two set at more than two.

## What the design hook blocks

AI purple and indigo hexes, the `#667eea` to `#764ba2` gradient, four or more gradients in one file, gradient text, backdrop blur, `border-left: 3-8px solid` accent cards, the `rgba(0,0,0,0.1)` shadow, hairline borders under 0.08 alpha, decorative blur over 20px, `filter: drop-shadow`, Inter / Geist / Space Grotesk in a font stack, Lucide icons, fake terminal-window props, `border-bottom` on headings, decorative `<hr>`, and eyebrows: an `eyebrow`, `kicker`, `overline` or `pretitle` class, an MUI `variant="overline"`, or a short uppercase or ALL-CAPS line directly above an `<h1>` to `<h6>`. A dynamic value or a plain label over a value passes.

Judgment-only visual tells (bento grids, three feature cards, fake testimonials, slide eyebrows, explainer captions, pills and status dots, corner labels) live in `references/design-slop-patterns.md` for the review agent.

## Tells learned from draft-versus-sent comparisons

Patterns caught by comparing AI drafts with what a person actually sent in the same thread.

1. Em dashes are banned outright, not at a density. The inline separator is a plain hyphen.
2. Over-committing. A draft said "locked" where the sender wrote "proposing". Never commit the author harder than the verified facts.
3. Compression that drops substance. The unit of cutting is the word, never the point.
4. Promise language versus act language. "I'll loop in the team" is a promise; "I have informed the team" is an act.
5. Duplicate artifacts. Revising by creating a second file and leaving the first is a slop workflow. Revise in place.
6. Fake completion language. "Done", "created", "sent" without a tool having run. No tool response, it did not happen.
7. Bold-lead paragraphs. A bold fragment as a pseudo-title, then body prose in the same paragraph. Drop the bold; write the sentence.
8. Middots as connective tissue. Use a word, a comma, or a line break.
9. Slide furniture. Page-number dots, upper-right kickers, per-slide section titles. Let the headline carry the point.
10. Over-titling. A label that repeats the headline, a footer descriptor repeated on every frame, a credit line stated twice.
11. Explainer furniture. A heading that glosses the artifact instead of naming the subject, and a footer caption that re-explains the slide above it.
12. Unranked points in an argument. An inventory (a sweep, a ledger, a roll-up) is exhaustive and flat by design. A thesis document (memo, proposal, decision doc) that reads flat has not found its argument: surface the three points that carry the decision, demote the rest.

13. An interface that explains itself. A subtitle under every heading, a greeting plus a welcome paragraph, a helper line under every button, numbered steps for a two-tap flow, a caption restating the chart, a disclaimer nobody asked for, a dashed note box telling the viewer what the screen is. Apps people use daily carry almost none of it. Show, do not tell. Run the deletion test in the next tell on every visible string.

14. Over-explanation, anywhere. The most repeated correction (42 flagged cases, listed in `references/copy-slop-dictionary.md` under "Flagged cases"). It shows up as: reassurance and disclaimers in UI, subtitles and helper lines, rationale riders on approvals, captions restating a visual, step lists for trivial flows, labels restating the title, internal or presenter text leaking into client-facing screens, jargon that then needs a gloss, and a preamble saying who asked for the doc or what it covers.
   - The deletion test: delete the line. If the reader still understands, still decides, or still finishes the task, it stays deleted. Apply it to every visible string and every sentence, not only the ones that look like filler.
   - What survives: labels, values, units, dates and "as of" stamps, errors that say what to do next, legal lines a regulator requires, and one short line before an action that cannot be undone. In a draft, the decision or the ask, and nothing that explains why unless the reader asked why.
   - Demos: scaffolding appears only where a viewer would otherwise be stuck (a code they must type, a password they must use). Never as reassurance. "No money moves", "Nothing you enter is sent", "This is a sample flow" all go. One demo marker per app at most, such as a quiet "Sample data" in the footer, never a box per screen.

## Less is more

From Jakub Krehel's essay (see References). AI makes adding cheap, so the work is deciding what to leave out.

1. Removal is the default. Every addition has to justify itself, and "it looks designed" is not a reason.
2. No gratuitous text. No label, caption or helper line the reader does not need, no eyebrow or kicker over a heading, no decorative badge, no explainer header or footer, no closing recap.
3. No decoration that carries no information. If deleting an element loses nothing, delete it.
4. Animation scales with how often it fires. Something used dozens of times a day (a menu, a hover, a tab switch, a toggle) gets little or no motion. A rare moment (first run, a finished upload, a page change) can have more. A 300ms menu opened 200 times a day costs the user six hours a year.
5. Decide what moves before tuning how it moves. For a menu opened all day, animate the close and skip the open and the hover fade.

The test: delete it and ask whether anyone would notice. If not, leave it deleted.

## Review gate after every implementation

Before presenting a feature, a document, a design, copy, or UI:

1. Sweep the user-facing surfaces: copy, docs, UI choices, generated designs, commit-adjacent prose.
2. Apply the five questions below, the tells above, and the relevant reference file.
3. Cut every word that carries no point. Present only the cut version.
4. Any UI: run the less-is-more pass. Delete eyebrows, badges and decoration that carry no information, and cut motion on anything that fires often. Then read every visible string on every screen and delete the ones that explain, instruct, reassure or justify, demo notes included. See tells 17 and 18 and the interface-copy section of `references/copy-slop-dictionary.md`.
5. Client-facing, published, or written in someone's voice: run the slop-detector agent.
6. Fix what it finds, then present. Never present with a "might be sloppy" caveat.

## Airless prose (review-only)

The 2026 Economist study found the modern machine tell is what AI leaves out: long, evenly-punctuated sentences with almost no semicolons or parenthetical asides, and paragraphs never broken by a short line. That cannot be a hook. The write gates are zero-tolerance, and a bullet list or a commit message lacks all of it by design, so a block would fire on writing that is fine. So it runs in review, never as a gate.

`scripts/flat_prose.py` reads a file or stdin, strips lists, code, tables and headings, and on flowing prose over ~150 words prints one plain nudge when several signals agree the prose is flat. It never blocks (exit 0 always) and never prints numbers. The slop-detector agent runs it in its density pass; run it yourself over any substantial prose block before presenting.

## The five questions

1. Would AI generate this by default? If yes, question every element.
2. Could this belong to any brand? If yes, it is not specific enough.
3. Is there a human fingerprint: a reference only a person would make, an imperfect choice, a voice?
4. Is this decorating or communicating? Remove decoration.
5. Would someone who knows the brand recognize this without the logo?

## Operating rules

- Specific beats generic. Real names, real numbers, real failures, real tools.
- Intentional beats default. If "why this?" is answered by "that is how it is usually done", it is slop.
- Rough edges signal a person. Asymmetry, an unexpected exact word, a fragment. Do not sand every edge.
- Vary rhythm. Short sentence, then one that takes its time, then short again. `scripts/flat_prose.py` checks this in review.
- Earn every element. Delete any paragraph, visual, or section whose removal loses nothing.
- Show receipts: real data, real screenshots, real process.
- Removing slop is half the job. A clean draft with no voice is its own tell; add stance and specificity, never new claims.

## Keeping it current

Every line a reader flags as slop becomes a regression case. `scripts/deslop_check.py --learn "<line>" --why "<their words>"` appends it to `flagged.txt` in the data folder (`$DESLOP_DATA`, default `~/.claude/deslop-data`; it holds the author's own messages, so it lives outside this repo). `scripts/regress.py` then fails until a check blocks every flagged line, and also fails when a check blocks any message in `his-sends-sample.txt`, the author's real sends (filename kept for existing installs). Run it after every change to a hook. Schedule both on a recurring check so a complaint never has to be made twice.

## References

- Jakub Krehel, "Less is more, more or less", https://jakub.kr/writing/less-is-more. Source of the less-is-more rules: removal as the default, and animation that scales with frequency.

## Files

| File | Purpose |
| --- | --- |
| `hooks/copy_slop_hook.py` | Copy gate |
| `hooks/design_slop_hook.py` | Visual gate |
| `hooks/artifact_slop_hook.py` | Artifact and Drive connector gate |
| `hooks/shape_tells.py` | Sentence-pair shapes, imported by the copy gate |
| `hooks/bash_doc_gate.py` | Bash gate for document pushes and heredoc writes |
| `scripts/deslop_check.py` | Command-line check, learn mode, push stamp |
| `scripts/regress.py` | Flagged lines must block, the author's sends must pass |
| `scripts/flat_prose.py` | Review-only advisory for airless prose (the absence tells); never blocks |
| `references/copy-slop-dictionary.md` | Full copy catalog, including judgment tells the hook cannot regex |
| `references/design-slop-patterns.md` | Visual and slide tells |
| `references/what-humans-do.md` | What to do instead |
| `references/build-a-voice.md` | Build a voice profile from the person's own writing when none exists |
| `references/image-slop-tells.md`, `social-slop-patterns.md`, `video-slop-tells.md`, `website-slop-formula.md` | Secondary catalogs by medium |
| `agents/slop-detector.md` | Audit agent: score, violations, top fixes |
| `agents/copy-humanizer.md` | Rewrite agent: strip tells, then add voice |

Whole-file audit (2026-11-02): `scripts/doc_audit.py <Slides or Docs id or link>` reads every line in a live deck or doc, speaker notes included, runs the copy checks, and flags deck-level shapes a single line never shows (the "Label: subtitle" headline on three or more slides, the same opener on three or more lines). The Bash push gate needs it on the same file id within 45 minutes before any batchUpdate to that file, and reads the text inside the push itself.
