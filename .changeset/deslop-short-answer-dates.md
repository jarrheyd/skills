---
"jarrheyd-skills": patch
---

Deslop blocks a "The short answer" or "Short version" label that ends a line or takes a colon, and, with house rules on, blocks log-style dates such as "lands 12-24" or "his 12-23 note" (day past 12) in the text of Docs and decks other people read (doc_audit.py on slide and doc text, where it leaves speaker notes alone; all batchUpdate push text, notes included; Docs tool calls the copy hook reads as doc sends). Chat sends, emails, tickets, file writes and deslop_check.py still let those dates through.
