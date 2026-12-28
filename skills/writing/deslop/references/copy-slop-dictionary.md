# Copy Slop Dictionary

The complete catalog of AI writing tells. Organized by type, with detection rules and fixes.

## Banned Phrases (Zero Tolerance)

These phrases are never acceptable in any context. They are the most recognized AI tells and should be caught by the hook.

### Opening/Transition Phrases
- "In today's fast-paced world..."
- "In the ever-evolving landscape of..."
- "In an era where..."
- "In this article/guide/blog post, we will..."
- "Have you ever wondered...?"
- "Are you struggling with...?"
- "What if I told you..."
- "Let's dive in / Let's dive deep / Let's unpack this"
- "Let's break it down"
- "Here's the thing..."
- "Here's why that matters"
- "At its core..."
- "It's worth noting that..."
- "It is important to note that..."
- "The bottom line is..."
- "In conclusion..."
- "Without further ado..."

### The "Not X, but Y" Family
The single most recognized AI pattern. Ban entirely.
- "It's not just X. It's Y."
- "It's not just about X — it's about Y."
- "X isn't just Y. It's Z."
- "This isn't just a tool. It's a revolution."
- "not only X but also Y" — a device The Economist's 2026 study found the models reach for, alongside "not X but Y" and the rule of three. Make the two points as two plain statements, or drop the frame. Blocked only when both halves sit in one sentence, so a bare "not only that" passes.
- Any reframe where the second clause inflates the first

### Aspirational Fluff
- "Unlock the power of..."
- "Unlock the potential of..."
- "Harness the power of..."
- "Elevate your workflow"
- "Revolutionize the way you..."
- "Transform how you..."
- "Reimagine what's possible"
- "Seamlessly integrate..."
- "Take your X to the next level"
- "Empower your team to..."
- "Supercharge your..."
- "Game-changer" / "Game-changing"

### Sycophantic Responses
- "Great question!"
- "Absolutely!"
- "I love that idea!"
- "That's a fantastic point!"
- "Excellent observation!"

### Filler Acknowledgments
- "And that matters."
- "And honestly?"
- "And here's the kicker."
- "Think about that for a second."
- "Read that again."
- "Let that sink in."

### Two-Word Wisdom Closers
- "Worth it."
- "Math checks out."
- "It tracks."
- "Make it make sense."
- "End of."

### Manufactured-Candor Openers
- "Honestly,"
- "Genuinely,"
- "Real talk."
- "I'll be honest,"
- "Here's the truth."
- "Let me be real."

### Inline Section-Header Substitutes
The pattern "Word: rest of sentence" used as pseudo-heading mid-paragraph:
- "The question: ..."
- "The setup: ..."
- "The result: ..."
- "The catch: ..."
- "The kicker: ..."

### Interface copy that explains itself (added 2026-10-08)
Apps do not explain everything. A model asked to build a screen writes a heading, then a subtitle restating the heading as an instruction, then a helper line under each control. Real products ship the label and stop.

Blocked by the hook (any file, including raw JSX text):
- "Click here to ..." / "Tap the button below to ..."
- "Here you can find ..." / "Below you will find ..."
- "Use this page to ..." / "This page lets you ..." / "This section shows ..."
- "Sign in to see your ..." / "Log in to access your ..."

Judgment, for the review (the hook cannot tell a label from a subtitle):
- A subtitle under a heading that says what the screen is for. "Statements" needs no "View and download your statements".
- "View your ...", "Manage your ...", "Track your ..." as body text. As a button label, fine.
- Helper text that restates the control: "You need your username and invitation code" above fields labelled Username and Invitation code.
- Numbered steps for something the next screen already walks through.
- Reassurance: "Your data is safe with us", "This only takes a minute", "Don't worry".
- Self-written disclaimers and "Please note" lines. Keep only what a regulator or a lawyer requires.
- Empty states that explain the feature. Say what is empty in a few words, offer the one action.
- Captions that describe the chart above them, tooltips that repeat the label, placeholder text that repeats the field label.
- "Need help? Contact ..." repeated on every screen. Once, where help lives.

Keep: labels, values, units, dates and "as of" stamps, errors that say what to do next, required legal lines, one short line before an action that cannot be undone, and a device hint only where the next thing that happens would surprise.

The test: delete the line. If a first-time user can still do the task, it stays deleted. Accessible names (aria-label, alt, screen-reader text) are not visible copy and stay.

### Rhetorical-Question Pile-Ups
Stacking two or three short rhetorical questions with no answer is an AI tic:
- "Top? Bottom? Both ends?"
- "What did you build? Why? For whom?"
- "Did it work? At what cost? Was it worth it?"

### "Not X. Not Y." Negation Ladders
The three-beat parallel negation, ending in a punchline:
- "Not 95. Not 98. Fifty for fifty."
- "Not a year. Not six months. Six weeks."
- "Not the model. Not the prompt. The harness."

### Either-Or Reductive Framing
- "Either it matches or it doesn't."
- "Either you ship or you don't."
- "Either X or Y." used to collapse nuance

### Generic Abstract Metaphors
- "Wherever it lives"
- "Moves the needle"
- "The right lever"
- "The missing piece"
- "Picking up steam"
- "Hits different"
- "The dial"

### "It came back X" passive constructions
- "It came back null."
- "It came back surprising."
- "It came back exactly as predicted."

### TikTok-Aphorism Patterns
- "X but make it Y"
- "If you know, you know"
- "iykyk" / "ick"
- "X is the new Y"

### Hyphenated-Compound Titles
Over-compounded noun phrases used as titles:
- "the-position-of-the-rule test"
- "the-thing-that-quietly-broke story"
- "the-X-that-Y framing"

### Dramatic Adjectives (2026 spike list)
These have 10-50x normal frequency in AI output:
amazing, astonishing, captivating, compelling, discerning, empathetic, engrossing, enthralling, evocative, exquisite, exemplary, groundbreaking, illustrious, ingenious, inspiring, insightful, mind-boggling, nuanced, paradigm-shifting, persuasive, pivotal, poignant, profound, remarkable, revolutionize, riveting, thought-provoking, transformative, unwavering, visionary

### Corporate Jargon Verbs
articulate, benchmark, comprise, contextualize, efficacious, elucidate, enable (as primary verb), facilitate, harness (metaphorical), holistic, implement, integrate, leverage, optimize, paradigm, proactive, substantiate, synergy, utilize, commence, endeavor

### Dramatic Action Verbs (AI overuses these for everyday actions)
amplify, boasts, cultivate, delineate, embody, emerge, empower, encompass, foster (metaphorical), galvanize, grapple, harmonize, illuminate, immerse, innovate, manifest, navigate (metaphorical), permeate, pioneer, redefine, resonate, revolutionizing, synthesize, transcend, uncover (metaphorical), unravel, unleashing, unveil, underscore

### Pretentious Nouns
advancement, aesthetic (as primary noun), authenticity (as primary noun), bastion, beacon, breakthrough, dynamics, endeavor, enhancement, enigma, ethos, exploration, gossamer, journey (metaphorical), labyrinth, metropolis (when not literal), possibilities (vague), remnant, tapestry, testament, vulnerability (when not literal), zeitgeist

### Tech-Metaphor Nouns

flywheel, moat, playbook, primitives, rail, rails, surface area

Borrowed operator vocabulary. AI writes "the payment rail is what makes it pay" and "same playbook, worse outcome" where "GCash transfers are instant and irreversible" and "the same scam, run again" say more. Density-flagged, not banned: Rails is a real framework and a playbook is a real document. Name the mechanism instead of the metaphor.

### Filler Adjectives That Add Nothing
authentic, bespoke, bustling, critical (without specifying critical to what), deep (metaphorical), daunting, dynamic (vague), essential, exciting (vague), innovative, informative, intrinsic, keen, renowned, robust, seamlessly, significant (without quantifying), tailored, vital

### Phrase Clusters to Ban

**"Revolutionary" cluster**: "breakthrough has the potential to revolutionize", "game changer", "groundbreaking advancement", "paradigm-shifting approach", "remarkable abilities", "transformative power", "revolutionize the way"

**"Journey/exploration" cluster**: "embark on a journey", "explore the fascinating world", "in the dynamic world of", "in the realm of", "in today's digital age", "let's uncover", "navigate the landscape", "navigate the nuances", "step into", "the world of", "unveil the secrets", "unlock the secrets", "dive into a curated selection"

**"Boundaries/progress" cluster**: "breaking barriers", "continue to advance", "continue to push the boundaries", "have come a long way", "mark a significant step forward", "paving the way", "push the boundaries", "rapid pace of development", "significant step forward", "significant strides"

**"Important to note" cluster**: "as previously mentioned", "as such", "in conclusion", "in essence", "in summary", "it is important to note that", "it remains to be seen", "it's important to note", "it's worth mentioning that", "it's worth noting that", "only time will tell", "to summarize"

**"Aims to" cluster**: "aims to bridge", "aims to democratize", "aims to foster innovation and collaboration", "by combining the capabilities", "by harnessing the power", "designed to enhance"

**"Veil & mystique" cluster**: "a tapestry of", "a testament to", "a treasure trove of", "behind the veil", "becomes increasingly evident", "due to the fact that"

### Structural / formula opening patterns
- "In today's [adjective] digital [noun]"
- "The [adjective] world of [topic]"
- "In an era of [X]"
- "When it comes to [X]"
- Bolded one-line opening statements followed by explanation

### Stylistic tells (density-based)
- **Uniform sentence length** — AI writes at one rhythm; humans vary widely
- **Passive voice dominance** — "is conducted by", "was implemented", "has been observed" stacked together
- **Lack of contractions** — never "I'm" / "you're" / "that's"; always full "I am" / "you are"
- **Hedging soup** — "one might argue", "it could be said that", "some would say"
- **All transition words at paragraph starts** — Furthermore, Moreover, Additionally, in sequence
- **Sycophantic em-dash interjections** — "— and this is the kicker — "

## Flagged Words (Density-Based)

These words aren't banned — they're real English words. But AI uses them at 10-50x the frequency of human writers. Flag when they appear more than once per 500 words.

### Tier 1: Strongest AI Signals
These words are almost never used by human writers in professional/marketing contexts but appear constantly in AI output.

**Verbs**: delve, utilize, spearhead, bolster, underscore, endeavor, foster, harness, streamline, leverage

**Adjectives**: pivotal, multifaceted, holistic, meticulous, nuanced, invaluable, groundbreaking, cutting-edge, robust, seamless

**Nouns**: tapestry, synergy, paradigm, underpinnings, linchpin, cornerstone, catalyst, nexus, realm, landscape (metaphorical)

**Adverbs**: "quietly" (as in "quietly revolutionary"), "arguably," "fundamentally," "inherently"

### Tier 2: Moderate AI Signals
Common enough in human writing but over-indexed by AI. Flag at 2+ per 500 words.

**Verbs**: navigate, elevate, optimize, showcase, highlight, emphasize, enhance, unlock, empower, revolutionize, curate

**Adjectives**: transformative, comprehensive, crucial, vital, dynamic, compelling, innovative, robust, vibrant, profound

**Nouns**: ecosystem, framework, trajectory, benchmark, intersection

**Transitions**: furthermore, moreover, consequently, notably, importantly, indeed, additionally, conversely, nevertheless, that said, it bears noting

### Tier 3: Context-Dependent
Not AI tells on their own but become tells in combination or at high frequency.

**Nouns**: journey (metaphorical), space (as in "the AI space"), stakeholders, deep dive, thought leadership, value proposition

**Phrases**: "moving forward," "at the end of the day," "when it comes to," "in terms of," "the fact that"

**Long words for short ones**: maximise/maximize (for "make the most of"), utilise, commence, endeavour, facilitate, leverage (as a verb). The 2026 Economist study found the models slip into polysyllabic or scientific vocabulary where a plain word would do. Not banned; flag at density and prefer the shorter word.

## Era-Specific Vocabulary (What's Hot Now)

AI vocabulary shifts as models are retrained and post-processing filters evolve.

| Era | Signature Words |
|-----|----------------|
| 2023-early 2024 | "delve" was THE tell |
| Mid 2024-mid 2025 | "bolstered," "crucial," "emphasizing" dominated |
| Late 2025-2026 | "emphasizing," "enhance," "highlighting," "showcasing" — "delve" dropped sharply |

**Why this matters**: If your copy uses the current era's AI vocabulary at density, it reads as freshly generated. Update your awareness as models shift.

## Punctuation and structure (2026 Economist study)

The Economist compared 1.2m words of LLM output (ChatGPT, Claude, Gemini, Grok) against journalism and novels. The 2026 tells turned out to be less about which words appear and more about what the writing lacks. These are absence patterns, so the hook cannot block them; catch them by reading.

- **Em dashes are no longer a reliable tell.** After recent model updates only Claude uses more em dashes than human writers; ChatGPT uses markedly fewer. deslop still blocks the em dash, but as a house style rule, not because a dash proves a machine wrote it. Do not treat a document's em dashes as evidence either way.
- **AI underuses commas and semicolons**, and uses almost no parentheses. Human writers reach for all three. An aside in parentheses or a semicolon joining two related clauses reads as human.
- **AI writes long sentences and rarely breaks a paragraph with a short one.** Vary the length. Let a three-word sentence land after a long one.
- **AI does not quote people.** Real reporting names a source and quotes them; that alone accounts for much of the missing punctuation. If the piece should have a voice in it, put one in.

## Structural Tells

These are harder to catch with keyword matching but equally damning.

### Em Dash Abuse (—)
AI uses em dashes as dramatic pauses at 5-10x human frequency. "The future of marketing — and it's closer than you think — is here."
- **Rule**: Maximum 1 em dash per 300 words of prose. Prefer commas, periods, or sentence restructuring.
- **Exception**: Em dashes in technical writing to set off parenthetical clauses are fine at moderate density.

### Uniform Paragraph Length
AI produces eerily balanced paragraphs — every paragraph approximately the same word count, same sentence count, same rhythm. Human writing is irregular: a 3-word paragraph followed by a 50-word paragraph.
- **Rule**: If all paragraphs in a piece are within 15% of the same word count, flag it.
- **Fix**: Vary deliberately. One-sentence paragraphs. Long flowing paragraphs. The irregularity IS the human signal.

### The Topic-Summary Sandwich
Every AI paragraph opens with a topic sentence and closes with a summary sentence. Real paragraphs often start in the middle of an idea, end abruptly, or let the reader draw the conclusion.
- **Rule**: If every paragraph has a clear thesis-first, summary-last structure, flag it.
- **Fix**: Start some paragraphs with examples. End some mid-thought. Trust the reader.

### Symmetric Bullet Points
AI bullet points are suspiciously uniform: same grammatical structure, same length, same pattern. Real bullet points are ragged.
- **Rule**: If all bullets are within 20% of the same word count and follow identical grammatical patterns, flag it.
- **Fix**: Let bullets be uneven. Some short. Some longer with sub-detail. Not every bullet needs the same structure.

### The Warm-Up Problem
AI repeats the obvious first (definition, why it matters, benefits) before getting to substance. The first 40% of AI content is throat-clearing.
- **Rule**: Start with the point. If the first substantive insight doesn't appear until paragraph 3+, cut everything before it.

### False Balance / Hedging
AI is terrified of taking a position. Everything is "nuanced" with "on one hand / on the other hand." Every claim is qualified with "arguably" or "it depends."
- **Rule**: Take a stance. If the piece hedges every point, it reads as AI trying not to offend. Specificity includes having an opinion.

### The Redundant Third Item
"Fast, efficient, and optimized for peak performance." The third item in AI lists always inflates into a longer phrase that means the same as the first two.
- **Rule**: If you list three things, each must add genuinely new information. If the third is the first two wearing a trenchcoat, cut it.

### Voiceless, Impersonal Tone
Correct and readable but with zero sense of a fallible, passionate human behind it. No opinions, no humor, no personality.
- **Rule**: Every piece of prose should pass the "who wrote this?" test. If the answer could be "anyone" or "no one," it needs voice.

### The Dramatic One-Word Sentence
"Know what else? / Typing like this. / The short sentences. / As if they're more special. / Impactful." Stacking single-sentence lines for false drama. Pure AI voice.
- **Rule**: One-word or one-phrase sentences work occasionally for emphasis. Three in a row is a tell.

### "You've been verbing. Verbing adverbly."
The pattern of [statement]. [Restatement with adverb]. Repetitive structure that sounds profound but says nothing new.
- **Rule**: If the second sentence restates the first with just an adverb added, delete it.

### 19 Paragraphs of Pontificating
AI generates volume, not density. Every paragraph should earn its place.
- **Rule**: If you can delete a paragraph and lose nothing, delete it. Aim for half the length, twice the substance.

## What to Do Instead

### Vary Sentence Rhythm
Short sentence. Then a longer one that takes its time. Then back to short. AI writes at one speed. Humans accelerate and brake.

### Use Contractions
"We're" not "We are." "Don't" not "Do not." "It's" not "It is." Formal register is AI's comfort zone. Contractions signal human.

### Be Specific Over Abstract
Not "many companies struggle with retention." Instead: "We lost 3 enterprise accounts in Q2 because onboarding took 6 weeks." Numbers, names, dates, tools, failures.

### Reference Real Things
Details that only someone who was there would know. The name of the coffee shop where the idea started. The Slack message that changed the direction. The exact error message that took 4 hours to debug.

### Start with the Point
Cut the introduction. Cut the context-setting. Cut "Before we dive in." Lead with the insight, the claim, or the story.

### Earn Every Paragraph
If you can delete a paragraph and the piece loses nothing, delete it. AI generates volume. Humans generate density.

### Have an Opinion
"X is better than Y because Z." Not "X and Y both have merits, and the best choice depends on your specific needs." Take a position. Back it up. Let the reader disagree.

## Carried from unslop (2026-08-18) — judgment patterns the hook can't regex

These need a reader, not a regex. The review gate and slop-detector agent apply them. The hook already blocks/warns the regex-able cousins (vague attributions, wordy phrases, false ranges, disclaimers, curly quotes, Title Case headings, bold overuse, "serves as").

- **Name-dropping without context.** Dropping a tool, company, framework, or person as if the reader already knows why it matters ("built on Kubernetes, powered by React, backed by leading VCs"). Fix: say what it does for this reader, or cut it. **Project-shorthand exception:** a team's own internal shorthand (person names, product names, "the pod") is NOT name-dropping when writer and reader both know it. This pattern is for external/marketing copy only.
- **Hollow "-ing" openers.** Gerund-led sentences that front-load a promotional verb: "Leveraging cutting-edge AI, the platform delivers...", "Empowering teams to...". Fix: lead with the subject and a plain verb — "The platform does X."
- **Elegant variation.** Calling the same thing three different names in one passage to avoid repetition ("the tool… the solution… the platform… the offering"). Reads as padding. Fix: pick one name and repeat it. Repetition is clearer than variety here.
- **False ranges.** "Everything from X to Y" where X and Y don't bound a real span ("everything from startups to enterprises", "from strategy to execution"). Fix: name the actual items, or cut the frame. (Hook warns on the literal "everything from … to …".)
- **Decorative emojis.** Emoji used as bullet points, section markers, or sprinkled for tone in prose (✨🚀🔥 leading list items). Fix: cut them; let the words carry it. **Documented-set exception:** a fixed, documented emoji used as a stable section marker in a recurring format (the same icon for the same section every time) is a scanning aid, NOT decoration. Never flag those. The tell is random/ornamental emoji, not a consistent header set.
- **Redundant labeled lists / unnecessary colons.** Every list item forced into "**Label:** sentence" when the label adds nothing, or a colon dropped mid-sentence for false weight ("The result: it worked"). Fix: if the label just restates the sentence, drop it; write the sentence. (Labels that carry real information, like "Pending:" in a status list, are fine; the tell is labels that carry none.)
- **Insincere agreement / manufactured candor mid-text.** "You're absolutely right to ask", "Great point", "Honestly," "To be fair" used as filler inside prose, not just as openers. Fix: cut; get to the content.

## Unslop-merge patterns (added 2026-08-27)

Ported from the Cursor "unslop" skill. The first four are enforced by the hook; the last two need human judgment.

- Weak copulas. "serves as", "stands as", "boasts", "features a". Say what it is or does: "is", "runs", "handles", "has". (hook: block)
- Empty -ing tails. A trailing participle that adds nothing: ", highlighting the...", ", ensuring...", ", reflecting...", ", underscoring...". Cut it, or start a new sentence with the concrete point. (hook: block)
- False ranges. "from X to Y" or "everything from X to Y" for two things that aren't a real spectrum. List the actual items or cut. (hook: block)
- Abstract jargon-as-technical. "substrate", "nexus", "paradigm", "flywheel", "north star", "vector" (when non-technical). Name the concrete thing. (hook: block; "vector" is judgment-only, legit in math/security)
- Synonym cycling. Rotating "the tool / the platform / the solution / the system" for one thing to avoid repetition. Pick one term and repeat it. Repetition reads as clarity, not as a mistake. (judgment)
- Colon overuse as a mid-sentence connector. "The reason is simple: it works" stacked repeatedly. Fine once; a tell at density. Use a period or a plain clause. (judgment)

The other half of the merge lives in `agents/copy-humanizer.md`: removing slop is only half the job, so the humanizer now has an explicit "add voice" step (de-sterilize) because sterile, voiceless prose is its own tell.

## From Wikipedia's "Signs of AI writing" (judgment tells the hook can't regex)

These need a reader. The hook already blocks the regex-able cousins (tool-remnant markers, chatbot outros, significance puffery, curly quotes, title case, weak copulas).

- **AI tool-remnant markers.** Literal leakage from the generating tool left in text: `:contentReference[oaicite:...]`, `[cite: 12]`, `contentReference`, `turn0search1`-style tokens. Instant tell, always delete. (hook: block)
- **Canned notability / media name-drop.** Proving importance by listing outlets instead of showing it: "featured in Vogue, Wired, and other publications". Cut, or state the one fact that matters. (judgment)
- **Undue significance / legacy framing.** "marked a pivotal moment in the evolution of...", "stands as a testament to...", "cemented its legacy". Overstatement standing in for evidence. Show the specific thing; drop the epitaph. (hook blocks the set phrases; judgment for the rest)
- **Outline-like conclusions.** The formulaic closer "Despite its success, X faces challenges... Looking ahead, future prospects...". A shape with no content. Cut it or replace with a concrete next fact. (judgment)
- **"Awards and Recognition" (and other "X and Y") section fixation.** AI reaches for legacy/recognition sections and paired-noun headings. Keep a section only if it carries real, sourced substance. (judgment)
- **Section summaries.** A recap sentence bolted to the end of every section ("In summary, the project..."). Trust the reader; delete. (judgment)
- **Heading-structure tells.** Headings that contain only other headings (no body), skipped levels (H2 to H4), several H1s in one document, or thematic-break rules sprinkled between sections. Structural residue of generation, not authored hierarchy. (judgment)
- **Collaborative / meta commentary.** Text addressing the reader or a reviewer directly, knowledge-cutoff disclaimers ("as of my last update"), or leftover placeholder/prompt text. None belong in finished copy. (hook blocks the common outros; judgment for the rest)
- **Vague connection terms.** "in connection with", "in relation to", "with regard to" where a plain preposition (about, for, with) is exact. (hook: block)

**Signs of HUMAN writing (the counter-signal - presence of these argues AGAINST slop):** the text predates late 2022; the author can explain why a specific choice was made; idiosyncratic, slightly irregular syntax; concrete references only someone present would know. Absence of every tell is not proof of a human - but these are what real authorship leaves behind. See `references/what-humans-do.md`.

## Formatting habits & eyebrows (2026-08-27)

- **Eyebrows / kickers.** A short ALL-CAPS or label line stuck above a headline ("THE PROBLEM", "INTRODUCING", "WHY IT MATTERS"). AI reaches for these to signal structure. Delete it; the headline carries itself. (design hook blocks it in HTML and JSX. See "Less is more" in `SKILL.md`.)
- **Random line breaks.** AI drops a line break mid-thought, or strands a single sentence on its own line for false weight. If the break is not a real paragraph or a real list item, it is decoration - close it up.
- **Stray leading dash / rule.** A dash or horizontal rule at the top of a section or slide as ornament. Cut it.
- **Explainer top-and-tail.** A header that restates what a section/slide is, plus a footer caption that re-explains it. Both are padding; the content is the explanation.
- **Explainer gloss headings.** A title that names the thing, then glosses the ARTIFACT rather than the subject: "The system, in two pictures", "Q3 at a glance", "Circle invites, explained", "A primer on webhooks", "Webhooks 101", "What this means for you", "The margin gap, and why it matters". The gloss describes the format or promises an explanation the body already is. Fix: keep the subject, drop the gloss. (hook: block. Narrow by design - a plain comma in a heading is legitimate and common, and "X: what changed" is a scope narrower rather than a gloss, so neither is flagged.)
- **Restatement.** Two adjacent sentences, or two adjacent bullets, making the same point. Fix: delete the second. (hook: blocks the near-verbatim form only. The synonym form - "The system is fast." / "It is quick." - reuses almost no words, scores near zero on overlap, and needs a reader. Note that parallel enumeration is NOT restatement: two ticket rows or "Sprint Planning" / "Sprint Review" share a template and carry different points.)

## Email & scannability tells (from a working email playbook)

For emails and any copy a busy person skims:
- **One takeaway per email.** If it has two asks, it is two emails.
- **Body supports the ONE main point** - every line earns its place or is cut.
- **Specific headlines**, not generic openers ("Quick update", "Hope you're well", "I wanted to reach out").
- **Cut unnecessary info; be punchy, not padded.** Limit to 1-3 key points.
- **Write for skimmers:** scannable, no blocks of text, 2-3 scrolls maximum.
- **Subject line: short and concise.** Preview text: one sentence that ADDS info, does not repeat the subject.
- **No fabricated claims** - never assert a number, outcome, or fact you cannot back.
- **No two-beat antithesis** ("it's not X, it's Y") and **no aphorism formulas** ("X, but make it Y", "X is the new Y"). Already blocked by the hook; called out here because they are the ones that slip into "polished" copy.

## Hook-and-reveal rhythms (added 2026-09-05, all enforced by the hook)

Short-form and social patterns that leaked into everything else. Every one is a regex in `copy_slop_hook.py`.

- Elliptical setup. A one- or two-word question as a drumroll, then the answer: "The best part? You don't lift a finger." / "Crazy thing? It actually worked." Fix: write the sentence. "You don't lift a finger."
- Suspense, then answer. "Scary truth? You're already behind." / "The catch? It costs nothing." Fix: state the fact.
- Unneeded justifier. "Here's the thing", "Here's the truth", "Truth is", "Let's be honest". The wind-up before a point that needed none. Fix: cut it.
- Revelation hook. "What nobody tells you about X", "The thing nobody says out loud", "The secret to X", "The real reason". Fix: name the fact.
- Big reveal. "What X actually is", "What X really means". Fix: say what it is.
- Overhype. "Changes everything", "game-changer", "mind-blowing", "you won't believe", "will revolutionize", "this is huge". Fix: the specific gain, with a number if there is one.
- "Fast-changing world", "rapidly changing landscape", "ever-changing market". Preamble. Fix: delete.
- "Dive into", "deep dive", "let's dive in". Fix: "look at", or just name the thing.
- Opposing shutdown. "You don't need more tools, you need a system." A false choice dressed as advice. Fix: make the recommendation and say why.
- Philosophical reduction. "AI is not automating jobs, it's automating tasks." / "This isn't a bug, it's a feature." The not-X-but-Y reframe in a lab coat. Fix: state the claim plainly and support it.
- "No X, no Y, just Z." A slogan shape. Fix: write the sentence.
- Three adjectives in a row. "Specific, careful, deliberate." Fix: keep the one that carries the point.
- Law of threes. "Fast. Cheap. Done." or a sentence that closes on three single words with no "and" ("fast, cheap, reliable."). A plain list with an "and" passes. Fix: one sentence, or say why all three matter.
- Every sentence the same length. Four or more sentences in a paragraph within a word of each other. Fix: vary the rhythm on purpose.
- Emoji as bullets or line openers. Fix: cut them; a documented, fixed section-marker set in a recurring format is the one exception (judgment, the hook still blocks it, use `DESLOP_SKIP_PATHS` for such files).

## Rhythm tells (2026-09-23)

Pattern checks catch words. These three catch the shape of the sentences, which is what survives a clean word-level pass and still reads as machine-written. Added after a release plan passed every existing check and was rejected on rhythm alone.

### Bold pseudo-heading on every block
A line that is nothing but `**Customer Support**` or `<strong>Operations</strong>`, then the content underneath. Announcing each block before saying anything is a labelling tic, and markdown already has headings for this. Fires at three or more in one file.

Instead: use a real heading, or drop the label and let the paragraph open with its own subject.

### Three short sentences in a row
Three consecutive sentences of nine words or fewer, all within two words of each other. Every clause carries the same weight and nothing is subordinated, which is the marching rhythm of generated prose.

Instead: join two of them and trail the reason on "since", "so" or "because". "The build is done. QA signed it off. The date holds." becomes "The build is done and QA signed it off on Tuesday, so the date holds."

### Closing line built to land
A paragraph that ends on a short abstract sentence carrying no number and no proper noun, following a sentence at least twice its length. It exists to sound final rather than to say anything. "Treat release day as a non-event." "That is the point."

Instead: delete it, or replace it with the fact it was gesturing at.

## Over-explaining the obvious (added 2026-10-12)
An author note: "i dont like words that overexplain ever. this is easily assumed. these overexplanations are such an AI tell."
Disclaimers and captions that tell the reader what the context already says: "Made up for today. Not an ML plan.", "What you saw today", "When ML runs it for real", "for demo purposes", "as you can see", "not production code". Cut the line. If context is truly missing, show it with a visual, never a caption. The hook blocks the common forms; the review gate catches the rest by asking of every line: would he assume this anyway?

## Flagged cases: over-explanation (mined 2026-10-13)

Mined from one author's pushback on AI drafts (July to October 2026). Client detail stripped. Where the fix is known, it follows the arrow. Use these as the bar: if a line looks like one of these, delete it.

### Reassurance, disclaimers and demo notes in UI
- 2026-10-13. A dashed "Demo: a sample flow. No money moves and no order reaches the bank." box on an app screen. -> Deleted. At most one quiet "Sample data" marker per app.
- 2026-10-13. An internal app: a greeting, a welcome, then a paragraph under it; a reassurance line ("a gap is something to talk about, never a penalty") he called corny. -> No greeting paragraph, no reassurance. "Show, not tell."
- 2026-10-12. Deck disclaimers "Made up for today. Not an X plan." and a "What you saw today" caption. -> Cut. "This is easily assumed."
- 2026-08-16. A family app telling the user what will happen later ("you will both get a circle of your own when they respond") and listing media limits up front. -> Information shows up just in time, at the moment it matters.
- 2026-08-21. App copy that narrates a feeling ("kept somewhere that makes it feel longer"). -> Deleted.

### Subtitles, helper lines and labels that restate
- 2026-10-08. A wealth app with a subtitle under every heading, "Sign in to see your portfolio", and "You need your username and invitation code" above fields with those labels. -> Labels only.
- 2026-10-11. A Q&A page with an answer line under every question. -> Questions only.
- 2026-10-13. A profile field labelled with a full sentence about writing your line. -> "Bio". Tap the text to edit; no separate view and edit buttons.
- 2026-10-12. An app home with too much info, including figures nobody needs at a glance. -> Removed.
- 2026-10-01. A travel app page with text action buttons and wordy cards. -> Every action button is an icon. Fewer words.
- 2026-08-14. Booking-app error text explaining the whole discount policy. -> "Minors and infants must travel with an adult." Brief but directional.

### Internal or presenter text leaking into client-facing work
- 2026-08-17. A user-facing journeys page opening with how the team tests each release, and screenshots showing a debugger banner. -> FAQ frames ("How to join") and clean screenshots.
- 2026-08-17. Internal phrasing ("the best product in the group") in a client deck. -> Cut. Keep the goal implicit.
- 2026-08-17. A payments deck using an internal system name the reader never sees. -> Lay terms, the name the reader knows.
- 2026-10-11. A theory page explaining that the firm does not work for free and mentioning an internal debate. -> Cut both. Visual, less text.
- 2026-10-02. Story lines narrating the team's feelings and promising work "being written now". -> Cut.

### Captions, explainer headers and slide furniture
- 2026-08-27. A slide footer re-explaining the slide, and a slide the presenter could say aloud. -> The bottom line removed and the slide cut. "I just need visuals."
- 2026-08-27. A dash at the top of slides, a header that explains the slide, a footer that explains it again. -> None of the three.
- 2026-09-01. Doc headings like "The system, in two pictures". -> "The system".
- 2026-09-04. A diagram brief with design notes and callouts inside the visual. -> Notes go in a message to the designer, not in the visual.
- 2026-07-23. A status deck repeating last meeting's info. -> High level; the rest is said aloud.
- 2026-10-11. A page of labelled boxes with captions that repeat the same point. -> Drawings, captions of a few words.
- 2026-10-05. A data flow diagram that was mostly text. -> A diagram, few words.

### Document preambles
- 2026-10-10. An options doc opening "X asked us to prepare Y. Before we build it, here are 5 ways to do it." -> Start at the options.
- 2026-07-28. A release update written like a requirements doc. -> Release-note lines showing the value.
- 2026-09-03. A status doc with long items. -> Short items, done first, grouped by feature.

### Jargon that then needs explaining
- 2026-08-17. Automated ticket comments "cryptic, theoretical, too wordy". -> Plain words, one idea per sentence.
- 2026-08-19. Questions for legal "so wordy and hard to understand". -> One plain question each.
- 2026-08-14. Product description copy "cryptic and marketing-y". -> Objective and straightforward.

## Thought-leadership tells (added 2026-10-26)

Found when an essay and LinkedIn drafts passed every check above and still read as AI. The word-level checks were clean. What gave them away was the shape of a generated think-piece. Sources: his own drafts (the case set), Wikipedia "Signs of AI writing" (Oct 2026 revision), Hiration "AI slop on LinkedIn" (2026), magicpost.in reach study of LinkedIn tells (Apr to Sep 2026), CNN on LinkedIn's slop classifier (2026-10-18).

### Enforced by the hook (copy_slop_hook.py, 2026-10-26)
- Thinker bridge. "Senge has a name for this", "Elena Verna said it well", "What helped was an old idea from Kahneman", "There's a line in...". A famous name dropped mid-post to turn a moment into a lesson. Every one of his drafts had exactly one, in the middle, as a template.
- Signpost reflection. "That last number bothered me the most", "This changed how I think about AI at work", "Building the valley taught me more about running a company than about AI". The sentence announces that an insight is coming instead of having it.
- Modest reveal. "The fix was boring." A drumroll dressed as humility.
- Zoom-out. "I think a lot of companies are about to...", "I think a lot of leading looks like this", "It's the same thing that happens in companies." The turn from my story to everyone's lesson.
- Imperative echo closer. "So count it." Fragment punch. "Same problem underneath."
- Era-sweep thesis. "So the scarce thing moved again. Factories were short on labor, offices were short on expertise, and now..." Think-piece register with a historical tricolon.
- "So ..." summary paragraph. A one-sentence paragraph that restates the data the reader just saw: "So it sounds like me and still doesn't know what I know."
- Matched closing pair. "A token count tells you how hard the machine worked. A paid invoice tells you whether anyone needed it." Two mirrored sentences built to land. (Pure anaphora that changes one word, "Only people can love. Only people can play.", is left alone; he writes that.)
- Balanced reversal. "I got the speed, and the quality stayed flat." / "Building got cheap, and coordinating stayed expensive." The not-X-but-Y antithesis hidden behind "and".

### Judgment only (the reviewer and the routine apply these)
- Forced parable. A small event, then an oversized lesson, with the story built backward from the takeaway (Hiration 2026). Test: would the author tell this story at dinner without the lesson attached? If the story only exists to deliver the point, it is a parable.
- The template arc. Moment, then a famous name, then the lesson, then a zoom-out to everyone, then a quiet callback to the opening image. One of these is writing. All five in order is a generator. Break the arc: drop the zoom-out, let the thinker come first, or end somewhere the opening didn't predict.
- Callback ending. The last line returns to the first image ("walking around a little pixel valley, looking for the '!'"; "They just waited a whole day."). Clever once, a signature when it is every post.
- Stacked statistics. "5 of 64... 168 of 239... about 13%... every 16 hours" in two sentences. Numbers used as rhetoric. Keep the one number the author would actually say out loud.
- Humility beat. A scheduled admission of uncertainty ("I don't know yet if this holds at company scale") placed where a template says humility goes. Real doubt is specific about what the author doesn't know and why.
- Everything resolved. Every paragraph has a job, nothing is left hanging, no tangent survives. Real posts wander: a Kindle on a trip, a reel from @blakeoftoday, a "(...lol)" aside about fake news. Uniform over-polish is itself the tell (Hiration 2026).
- Corrective framing (new mid-2026). "rather than", "does not establish", "should not be confused with". Wikipedia notes these were near unheard-of before July 2026. Fine once; a tell when it sets up the thesis.
- No lived detail. Since 2026-07-27 LinkedIn's slop classifier pushes down posts with no concrete detail or lived experience, and posts with concrete detail gained about 21% reach (magicpost.in). Lived detail means a place, a time of day, who was there, what he actually typed, what he got wrong.

## Story tells (2026-11-16, reel DaWHIQCPmLM, StoryScope arXiv 2604.03136)
The study behind deslop part 2 (e3, e4). Three tells it measured on AI stories, and the one that is ours because we run on Claude.
- Feeling as a body part. "My chest tightened", "a knot in my stomach", "her heart sank". Humans say they were sad and move on. (hook: block, `check_body_feelings`)
- Moral spelled out. The model states what the story meant 77% of the time, humans 52%. Same family as forced parable and the "So ..." paragraph. Fix: end on the last thing that happened. (judgment)
- Everything resolves. 79% of AI stories have no subplot. See "Everything resolved" above. (judgment)
- Claude's flat tension. Claude tells a fire and the weather in the same calm voice, and the stakes never climb. In our drafts it shows up as a problem, a delay and a win all written in one level tone. Fix: let the bad part sound bad ("this broke twice and i was annoyed"), and put the worst moment where it happened, not smoothed into a summary. (judgment, slop-detector)

## Red-flag phrases (2026-11-08, carousel DfQcCnSj3ns)
Source: the "Phrases & words that are my AI RED FLAGS" carousel. Already caught before this pass: "Here's what most people miss", "No X. No Y. Just Z.", "The best part?", "The truth?", stacked one-word fragments, "Read that again."

Added to the hook:
- The plain reframe without "just": "It's not a tooling problem, it's a people problem", "That's not a model problem. It's a context problem."
- Fake secrets: "the part no one talks about", "no one will say out loud", "say it out loud".
- "And honestly?" as a drumroll.
- Mic-drop closers: "That's the whole point." at the end of a paragraph, "That's it. That's the post."
- Figurative words only: "quietly" plus a big verb (reshaped, shipped, took over), "unlock" plus an abstract noun (value, growth), "is carrying the whole X", "didn't land" about a reaction, "small X pile up".

Literal uses pass: "if the APIs land dec 7", "the PR didn't land until Friday", "tickets pile up when a teammate is out", "its not on staging yet, its on dev".


## Reel round 11-15 (jelitaayladiary, laurabelgray, okaashish)

Three posts listing AI writing tells, 40 example lines in all. Before this round the hook caught 22 of them; 12 patterns added on 11-15 bring it to 34. Media and verbatim slides: `media/d1-*`, `d6-*`, `d7-*`.

Now enforced: the "biggest surprise?" setup, the fake-out question ("The best stories in your emails? They're ..."), "And that? That's ...", "and somewhere along the way", "On a Tuesday." as a punchline, the owed-me-money and houseguest similes, "the ones that set us free", comment-section clones ("thanks for sharing this powerful reminder", "... really is essential, isn't it?"), "wasn't just about X, it was also about Y", and the chatbot offer closer ("if you want I can draft a more ... version").

Left to review, never a hook: single words ("gentle", "shift", "deeply", "honestly" without the question mark), a plain list of three, and stacked one-line paragraphs (broetry, see `social-slop-patterns.md`). Laura Belgray's own caveat holds: none is a tell alone; the pile-up is. They false-fire on real writing as hooks.

## Shown-copy sourcing and sweep headlines (2026-11-25)
His words on an Acme release page: "saying sources like 'From the Product Tracker, Delivery Timeline, last saved Nov 24, 5:41pm by Jane Doe. Dates are business go-live dates. The last deploy before the holiday freeze is Dec 11.' is verryyyy AI tell... no need to mention sources AT ALL. But even copies mention 'Every Acme release, across all pods' like that is such AI tell."

Enforced by the hook (`check_shown_copy` in copy_slop_hook.py):
- Source attribution. A line telling the viewer where the data came from or when it was saved: "From the <X>, last saved <date> by <name>", "last updated Nov 24 by Ysobella", "as of Nov 24, pulled from the tracker", "pulled from the Motherboard sheet", "according to the delivery tracker", "based on data from ...". On HTML, JSX/TSX, Vue, Svelte, and scripts that emit HTML, a bare "Source:" / "Data source:" / "Data from" label blocks too. Fix: delete the line. The page shows the data; the source lives in SOURCES.md or the vault note.
- Totalizing sweep headlines. "Every Acme release, across all pods", "All your releases in one place", "Everything you need to ship", "Releases, all in one view", "<X>, in one view". Fix: name what is actually on the page ("Acme releases").

Where it does not run: code comments and Python docstrings, tests, README, CLAUDE.md, SKILL.md, AGENTS.md, commit messages, *.jsonl, and notes whose job is sourcing (SOURCES.md, research-*.md, now.md, status.md, backlog-log.md, anything under _meta/, _prep/, _usage/, memory/, rule-notes/, research/, references/, agents/, examples/, experiments/, findings/, schema/). In other markdown only the phrase shapes block, since runsheets and specs carry a "Sources:" line on purpose. A CLI print of "Source:" is terminal output and passes. An image license credit that must stay goes as "Photo: <name>, <license>", which passes.

## Comma-pair headlines (2026-11-25)
His words: "'Go-lives, November to March' is still sloppy tho? why cant deslop catch '[phrase], [phrase]'".
- Blocks an h1-h3 or title in shown copy made of two short fragments joined by one comma: "Go-lives, November to March", "Your data, your way".
- Fix: name the thing plainly ("Acme roadmap"); dates and counts belong in the content.
- Passes: a one-word second part ("Cebu, Philippines"), sentences with end punctuation, or a line marked `comma-heading-ok: <why>`.
- Hook: copy_slop_hook.check_comma_headings, called from check_shown_copy; tests in test_shown_copy.py.

## Short-answer labels and log-style dates (2026-12-25)
His words, 12-20 on a client doc: "it is so easy to see this is ai slop as soon as i opened the document and saw 'the short answer' i dont say that at all". 12-24 on a deck: "Mm-dd ... one of the quick things on the first few slides i can catch as ai tell".
- Blocks a "The short answer", "Short version" or "Here's the short answer" label at the start of a line that ends the line or takes a colon or a spaced hyphen, in every mode ("The short answer is no" passes). Fix: call it a summary, or say the answer.
- House rule (house.py): blocks a date written as our logs write it ("lands 12-24", "his 12-23 note", "12-24 10:23pm") only in the text of a piece other people read (day past 12; doc_audit.py leaves speaker notes alone): doc_audit.py on a live Doc or deck, all text of a batchUpdate push (speaker notes included, so a push is stricter than the audit), a Docs tool call the copy hook reads as a doc send (a Drive connector upload is caught by doc_audit.py at the To review door). Fix: Dec 24.
- Passes: count ranges ("10-12 people", "on 10-12 key accounts"), time slots ("from 10-12", "10-12: Opening"), age bands ("(10-12)"), any pair with a day of 12 or under, ISO dates, chat sends, emails, tickets, file writes and deslop_check.py (our notes use mm-dd).
- Hook: piece_tells.check_piece_tells via run_send_checks(body, "doc"); tests in tests/deslop/test_piece_tells.py.

## Lines that lean on a past meeting (2026-12-26)
His words, 12-21 on a client proposal: "referencing sources, specific dates, etc for a specific document is such an AI slop ... If i was the president and i see 'based on what we shared last oct 23' like what is that".
- Blocks, in a Doc or deck others read and with house rules off too: "based on what we shared", a shared, presented, sent, agreed or aligned verb with a person opening the clause (after a lead-in like "last week" or "then") or "as" before it and a month name with a day after it ("we shared a first look on October 27", "as presented in Sept 4"), the same verb with "last" and a date, and a dated meeting a word points back at ("per our Oct 23 deck"). Fix: say the thing itself so the piece stands on its own.
- Passes: a month counts only as a whole word, full or short (Oct, October), so "agreed on decision 2" and "aligned on market 3" pass; a plain future date ("Ships Dec 24") and schedule lines in a SOW ("Final concepts presented on Jan 15", "after the Jan 15 workshop"); chat sends, emails, tickets and file writes, since a teammate who was in the meeting knows it.
- Hook: piece_tells.check_provenance_dates, run by check_piece_tells via run_send_checks(body, "doc"); tests in tests/deslop/test_piece_tells.py.
