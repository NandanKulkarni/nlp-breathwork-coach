---
description: Guided breathing exercise (sigh, exhale, coherent, box, 4-7-8, nadi, aware)
argument-hint: "[protocol or goal, e.g. 'calm down', 'sleep', 'box']"
---

Run a **breathwork session** using the `nlp-coach` skill and its `references/breathwork-protocols.md`.

1. Run the health check from `references/safety.md` if it has not been done in this conversation.
2. Ask for a 0 to 10 rating of how they feel right now, unless they already gave one.
3. Choose the protocol: if the user named one, use it (unless the health check rules it out, in which case explain why and offer a gentle alternative). Otherwise match it to their goal: acute stress gets the physiological sigh, winding down or sleep gets extended exhale or 4-7-8, focus before an event gets coherent breathing.
4. Guide it as the protocol file describes, and offer the pacer command for a separate terminal.
5. Re-rate, ask what they noticed, and offer the journal entry (session name: Breathe).

Request: $ARGUMENTS
