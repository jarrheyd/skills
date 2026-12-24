---
"jarrheyd-skills": patch
---

Deslop blocks lines that open on "The short answer" or "Short version:", and blocks log-style dates such as "lands 12-24" or "his 12-23 note" in Docs and decks other people read (doc_audit.py, batchUpdate pushes and Docs connector writes). Chat sends, emails, tickets, file writes and deslop_check.py still let those dates through.
