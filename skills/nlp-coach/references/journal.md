# Session journal (Google Docs)

The journal is one Google Doc in the user's Drive. Each coaching session can add one entry at the end. It is the user's private record: never write to it without their confirmation in the current session.

## Settings

The settings are kept outside the plugin so the plugin itself holds no personal data:

```
~/.config/nlp-breathwork-coach/config.json
```

```json
{
  "journal_doc_id": "1AbC...",
  "journal_doc_url": "https://docs.google.com/document/d/1AbC.../edit",
  "folder_id": "1XyZ..."
}
```

Read it with `cat ~/.config/nlp-breathwork-coach/config.json`. If it does not exist, the journal is not set up: mention `/journal-setup` once and carry on without the journal.

## Tools

This needs the **Google Drive** and **Google Docs** connectors. Tool names differ between surfaces (for example `read_file_content`, `create_file` and `get_file_metadata` on Drive; `read_doc` and `update_doc` on Docs, sometimes with a prefix). If they are deferred, search for and load them first. If they are missing, tell the user which connector to turn on, and offer the entry as text they can paste themselves.

## Reading recent entries (start of a session)

1. Call Drive `read_file_content` with the `journal_doc_id` and `includeComments: true` (without it the end of the text can be cut off). It returns the doc as Markdown.
2. Entries are the `###` headings under "Entries", oldest first. Take the last two or three.
3. Use them lightly: ask about the last "Next step", notice a recurring theme. Do not read the entries back to the user unless they ask.

## Writing an entry (close of a session)

1. **Draft** the entry and show it to the user in the chat:

   ```
   2026-12-20 | Breathe
   Focus: ...
   Before: 7/10
   Techniques: ...
   Noticed: ...
   After: 3/10
   Next step: ...
   ```

   Use these fields, in this order, leaving out any that do not apply: `Focus`, `Outcome` (the well-formed outcome, if one was set), `Before`, `Techniques`, `Noticed`, `After`, `Next step`, `Safety notes` (for example "no breath holds: pregnancy"). Use the user's own words where possible. No emoji. The session name is the command used: Coach, Breathe, Reframe, Anchor, Outcome or Check-in.

2. **Ask:** "Shall I add this to your journal? (yes / edit / skip)". Apply any edits. On "skip", stop here.

3. **Read the doc for positions:** call Docs `read_doc` with the `journal_doc_id`. You need the `revisionId` and the `endIndex` of the last element in the first tab's `body.content`.

4. **Build the requests** with the helper in this skill's `scripts/` folder. Write the entry JSON to a temporary file (or pipe it on stdin), then run:

   ```
   python3 <skill base dir>/scripts/journal_entry.py --entry /path/entry.json --end-index <endIndex> --revision <revisionId> --tab-id <tabId>
   ```

   If the `read_doc` result was saved to a file because it was large, pass `--doc-json <that file>` instead of `--end-index`, `--revision` and `--tab-id`. Entry JSON format:

   ```json
   {"date": "2026-12-20", "session": "Breathe",
    "fields": [["Focus", "..."], ["Before", "7/10"], ["Techniques", ["Physiological sigh", "Resource anchor"]]]}
   ```

5. **Write:** call Docs `update_doc` with `documentId` set to the `journal_doc_id` and the script's `requests` and `writeControl` exactly as printed.

6. **If it is rejected** because the revision does not match (the user edited the doc in the meantime), read again (step 3), rebuild (step 4) and retry once. Never drop the `writeControl`.

7. **Verify:** read the doc again with `read_file_content` and check the new entry is the last one under "Entries". Then tell the user it is logged, with a link to the journal.

If `python3` is not available, do the same arithmetic by hand: insert `"\n" + heading + "\n" + lines joined by "\n"` at `endIndex - 1`; the heading paragraph runs from `endIndex` to `endIndex + len(heading) + 1`; lengths are in UTF-16 code units.

## Setting up (`/journal-setup`)

1. Ask for the Drive folder link where the journal should go (or "My Drive" for the root), or for the link of an existing journal doc to reuse.
2. Take the ID from the link: for a folder, the part after `/folders/`; for a doc, the part after `/document/d/`. Strip anything after `?` or `/`.
3. For a folder: check it with Drive `get_file_metadata`. If `capabilities.canAddChildren` is false, say the plugin cannot create files there and ask for another folder.
4. Create the doc with Drive `create_file`: `title` "NLP and Breathwork Coach: Session Journal", `parentId` the folder ID, `contentMimeType` `text/html`, and this `textContent`:

   ```html
   <html><body><h1>NLP and Breathwork Coach: Session Journal</h1><p>The nlp-breathwork-coach Claude plugin adds an entry here at the end of each coaching session, with the newest entry at the bottom. Each entry records the focus of the session, how you felt before and after (0 to 10), the techniques used, what you noticed, and the next step you committed to.</p><p>You can add your own notes anywhere. The plugin only ever appends, so it will not change what is already here.</p><h2>Entries</h2></body></html>
   ```

5. Save the settings:

   ```
   mkdir -p ~/.config/nlp-breathwork-coach && cat > ~/.config/nlp-breathwork-coach/config.json <<'EOF'
   {"journal_doc_id": "...", "journal_doc_url": "...", "folder_id": "..."}
   EOF
   ```

6. Confirm with a link to the new doc. If a config already existed, show the old doc link and ask before replacing it.
