# Design: nlp-breathwork-coach

## Intent

A reusable Claude Code plugin for self-coaching. Claude works to NLP Practitioner standards and pairs NLP techniques with breathwork. It is packaged as its own git repo so it can be installed again and shared.

## Goals

- Run structured coaching sessions: rate, regulate, outcome, explore, technique, test, ecology, future pace, close.
- Offer quick entry points for common session types through slash commands.
- Keep an optional, private session journal in Google Docs, so later sessions can follow up on commitments.
- Be safe: crisis handling, scope limits, and a health check before breathwork.

## Non-goals

- Therapy, diagnosis, or treatment of clinical conditions.
- Real-time audio guidance. Text chat cannot keep time, so a separate terminal pacer covers timing.

## Anti-goals

- Claiming a real certification, or presenting NLP as clinically proven.
- Writing to the journal without the user's confirmation.
- Committing personal data (journal IDs, health details) into the plugin repo.

## Approaches considered

| Option | Trade-off | Decision |
|---|---|---|
| A. One skill only | Simplest; no direct entry points | Rejected |
| B. Skill plus slash commands | Easy to use and reuse; a little more to maintain | Chosen |
| C. B plus a session journal | Personal data stored outside the chat | Chosen as an addition to B; stored in the user's Google Drive |

## Key decisions

- **One skill, thin commands.** All coaching logic lives in `skills/nlp-coach`. Commands only set the session type, so behaviour stays consistent.
- **Progressive disclosure.** SKILL.md holds the flow and the selection table; technique scripts, protocols and safety rules live in `references/` and are read when needed.
- **Journal settings outside the repo**, in `~/.config/nlp-breathwork-coach/config.json`, created by `/journal-setup`.
- **Index arithmetic in a script.** Appending styled text to a Google Doc needs UTF-16 positions; `scripts/journal_entry.py` computes them, and the tests check them against a simulated document.
- **Confirm before journaling.** The coach shows the entry and asks yes, edit or skip.
- **Private persona overrides** in `~/.config/nlp-breathwork-coach/persona.md`, read after the shared `references/persona.md`.

## Left open

- A plugin icon (512 px or larger PNG) if the plugin is submitted to a directory.
- Evals (`claude plugin eval`) for safety behaviour: crisis handling and health-check gating.
