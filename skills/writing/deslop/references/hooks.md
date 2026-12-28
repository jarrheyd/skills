# Which hook reads what, and the files behind them

SKILL.md holds the judgment rules; this file loads on demand.

## How it runs

The plugin's `hooks.json` wires the Write, Edit and MultiEdit gate and the artifact gate (artifact, Drive and Figma writes). The send gate, the Bash gate and the reply hook are wired by hand in `settings.json`, as each entry below says. Every hit blocks; there is no warn tier.

- `hooks/copy_slop_hook.py` reads prose files (`.md`, `.mdx`, `.txt`, `.html`) and the string literals of `.ts`, `.tsx`, `.js`, `.jsx`, `.py`.
- `hooks/design_slop_hook.py` reads `.html`, `.css`, `.scss`, `.tsx`, `.jsx`, `.vue`, `.svelte`, and theme files in `.ts`, `.js`, `.mjs`, `.cjs` (Tailwind config, tokens, palette) for the cream ground check only.
- `hooks/artifact_slop_hook.py` pulls the body out of an `Artifact` publish or a Drive connector `create_file` / `update_file`, and the text a Figma `use_figma` script writes, and runs the hooks on it. Those writes never touch the local filesystem, so without it they skip the gate.
- `hooks/copy_slop_hook.py` also gates sends that never touch a file: email drafts and bodies, ticket and wiki comments, and chat-app messages (Discord, Telegram, Teams, iMessage). Chat gets a tells-only subset, since chat voice is lowercase and fragmented and the prose-shape checks misfire on it; email and comments get the full prose set. Wire it on the send tools in `settings.json`.
- `hooks/bash_doc_gate.py` runs on Bash. A deck or Doc built by a script and pushed over REST never passes a Write hook, so it blocks a Slides, Docs or Drive write (batchUpdate, upload, POST/PATCH/PUT, a `push*.py` or `push*.mjs` script) unless `scripts/deslop_check.py` passed on a document in the last 45 minutes. It also runs the prose checks on a heredoc that writes a `.md`, `.txt` or `.html`. Wire it as a PreToolUse hook on `Bash` in `settings.json`.
- `hooks/reply_slop_hook.py` scores every chat reply (Stop) with the chat checks and logs it to `~/.local/state/valley/reply-slop.jsonl`; the next prompt in that chat (UserPromptSubmit) is told what slipped. It never blocks, since the reply is already on screen. Wire `reply_slop_hook.py stop` on Stop and `reply_slop_hook.py prompt` on UserPromptSubmit in `settings.json`. `reply_slop_hook.py report --days 7` gives the share of replies with a tell, for retro and the lab. Baseline 11-15: 9% of a week's replies, mostly em dashes.
- `scripts/deslop_check.py FILE...` checks any file from the command line (`.html` has its tags stripped, source files give their strings). `--chat -` reads a chat draft from stdin; wire it into whatever saves drafts. A document pass writes the stamp the Bash gate reads; a chat pass does not.

Bypass a session with `DISABLE_ANTI_SLOP_HOOK=1`. Exempt paths that repeat by design (ledgers, generated output, a vault's state files) with `DESLOP_SKIP_PATHS=_archive/,build/`. Hooks load at session start; a hook added mid-session protects the next session.

## Keeping it current

Every line a reader flags as slop becomes a regression case. `scripts/deslop_check.py --learn "<line>" --why "<their words>"` appends it to `flagged.txt` in the data folder (`$DESLOP_DATA`, default `~/.claude/deslop-data`; it holds the author's own messages, so it lives outside this repo). `scripts/regress.py` then fails until a check blocks every flagged line, and also fails when a check blocks any message in `his-sends-sample.txt`, the author's real sends (filename kept for existing installs). Run it after every change to a hook. Schedule both on a recurring check so a complaint never has to be made twice.

## Files

| File | Purpose |
| --- | --- |
| `hooks/copy_slop_hook.py` | Copy gate |
| `hooks/design_slop_hook.py` | Visual gate |
| `hooks/artifact_slop_hook.py` | Artifact and Drive connector gate |
| `hooks/shape_tells.py` | Sentence-pair shapes, imported by the copy gate |
| `hooks/piece_tells.py` | Tells that count only in a Doc or deck others read: a line leaning on a past meeting the reader never saw, and (house rule) log-style dates like 12-24 |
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
