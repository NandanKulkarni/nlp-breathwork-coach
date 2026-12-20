---
description: Set up (or change) the Google Docs session journal
argument-hint: "[Google Drive folder link, or a link to an existing journal doc]"
---

Set up the coaching journal by following "Setting up" in the `nlp-coach` skill's `references/journal.md`.

Link from the user: $ARGUMENTS

If no link was given, ask for the Drive folder where the journal should go, or for an existing journal doc to reuse. If `~/.config/nlp-breathwork-coach/config.json` already exists, show the current journal link and ask before replacing it.
