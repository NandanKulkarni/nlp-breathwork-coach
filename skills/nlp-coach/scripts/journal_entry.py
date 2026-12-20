#!/usr/bin/env python3
"""Build the Google Docs update_doc arguments that append one session entry
to the coaching journal.

Appending at the end of a Google Doc needs exact UTF-16 positions for the
heading and body paragraphs, and those are easy to get wrong by hand. This
script does that arithmetic and prints a JSON object you can pass straight to
the Google Docs connector's update_doc tool.

Usage:
  journal_entry.py --entry entry.json --doc-json read_doc_result.json
  journal_entry.py --entry entry.json --end-index 455 --revision REV [--tab-id t.0]
  echo '{...}' | journal_entry.py --entry - --end-index 455 --revision REV

entry.json:
  {
    "date": "2026-12-20",
    "session": "Breathe",
    "fields": [
      ["Focus", "Nerves before Friday's interview"],
      ["Before", "7/10"],
      ["Techniques", ["Physiological sigh", "Resource anchor"]],
      ["Noticed", "Shoulders dropped after the third sigh"],
      ["After", "3/10"],
      ["Next step", "Fire the anchor before the call on Friday, 10:00"]
    ]
  }

The script only builds requests; it never calls Google itself.
"""

import argparse
import json
import sys


def utf16_len(text):
    """Length of text in UTF-16 code units, the unit Google Docs indexes in."""
    return len(text.encode("utf-16-le")) // 2


def clean(value):
    """One entry line must be one paragraph: flatten lists and newlines."""
    if isinstance(value, (list, tuple)):
        value = "; ".join(str(v) for v in value)
    value = str(value)
    return " ".join(part.strip() for part in value.splitlines() if part.strip())


def extract_doc_position(doc_json):
    """Return (end_index, revision_id, tab_id) from a read_doc result.

    Accepts the connector's wrapper ({"content": {...}}) or the bare
    documents.get JSON, with or without tabs. The end index is the endIndex of
    the last element in the first tab's body.
    """
    doc = doc_json.get("content", doc_json)
    revision = doc.get("revisionId")
    tab_id = None
    if doc.get("tabs"):
        tab = doc["tabs"][0]
        tab_id = tab.get("tabProperties", {}).get("tabId")
        body = tab["documentTab"]["body"]
    else:
        body = doc["body"]
    end_index = body["content"][-1]["endIndex"]
    if not revision:
        raise ValueError("read_doc result has no revisionId; read the doc again")
    return end_index, revision, tab_id


def build_requests(entry, end_index, revision, tab_id=None, doc_id=None):
    """Build update_doc arguments that append `entry` before the body's final newline."""
    heading = clean(f"{entry['date']} | {entry.get('session', 'Session')}")
    lines = []
    for label, value in entry["fields"]:
        label = clean(label)
        text = clean(value)
        if text:
            lines.append((label, text))
    if not lines:
        raise ValueError("entry has no non-empty fields")

    # Insert just before the body's final newline. The leading "\n" closes the
    # current last paragraph; the last entry line reuses the body's final
    # newline, so the text ends without one.
    at = end_index - 1
    text = "\n" + heading + "\n" + "\n".join(f"{l}: {v}" for l, v in lines)

    def rng(start, end):
        r = {"startIndex": start, "endIndex": end}
        if tab_id:
            r["tabId"] = tab_id
        return r

    location = {"index": at}
    if tab_id:
        location["tabId"] = tab_id

    requests = [{"insertText": {"location": location, "text": text}}]

    heading_start = at + 1
    heading_end = heading_start + utf16_len(heading) + 1  # include its newline
    requests.append({
        "updateParagraphStyle": {
            "range": rng(heading_start, heading_end),
            # spaceAbove is explicit: the split copies the previous paragraph's
            # (often 0pt) spacing, which would glue entries together.
            "paragraphStyle": {"namedStyleType": "HEADING_3", "keepWithNext": True,
                               "spaceAbove": {"magnitude": 14, "unit": "PT"}},
            "fields": "namedStyleType,keepWithNext,spaceAbove",
        }
    })

    body_start = heading_end
    body_end = at + utf16_len(text) + 1  # + the final newline the last line owns
    requests.append({
        "updateParagraphStyle": {
            "range": rng(body_start, body_end),
            "paragraphStyle": {"namedStyleType": "NORMAL_TEXT"},
            "fields": "namedStyleType",
        }
    })
    # Inserted text can inherit bold/italic from the paragraph it split.
    requests.append({
        "updateTextStyle": {
            "range": rng(body_start, body_end - 1),
            "textStyle": {},
            "fields": "bold,italic",
        }
    })

    pos = body_start
    for label, value in lines:
        line_len = utf16_len(f"{label}: {value}")
        requests.append({
            "updateTextStyle": {
                "range": rng(pos, pos + utf16_len(label) + 1),  # "Label:"
                "textStyle": {"bold": True},
                "fields": "bold",
            }
        })
        pos += line_len + 1

    # Space is set last: a NORMAL_TEXT request can clear it.
    requests.append({
        "updateParagraphStyle": {
            "range": rng(body_start, body_end),
            "paragraphStyle": {"spaceBelow": {"magnitude": 4, "unit": "PT"}},
            "fields": "spaceBelow",
        }
    })

    args = {"requests": requests, "writeControl": {"requiredRevisionId": revision}}
    if doc_id:
        args = {"documentId": doc_id, **args}
    return args


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--entry", required=True, help="entry JSON file, or - for stdin")
    p.add_argument("--doc-json", help="saved read_doc result to take positions from")
    p.add_argument("--end-index", type=int, help="endIndex of the body's last element")
    p.add_argument("--revision", help="revisionId from a read_doc taken after your last write")
    p.add_argument("--tab-id", help="tab ID, when the doc has tabs (for example t.0)")
    p.add_argument("--doc-id", help="include documentId in the output")
    a = p.parse_args(argv)

    entry_src = sys.stdin if a.entry == "-" else open(a.entry, encoding="utf-8")
    with entry_src as f:
        entry = json.load(f)

    if a.doc_json:
        with open(a.doc_json, encoding="utf-8") as f:
            end_index, revision, tab_id = extract_doc_position(json.load(f))
        tab_id = a.tab_id or tab_id
    elif a.end_index is not None and a.revision:
        end_index, revision, tab_id = a.end_index, a.revision, a.tab_id
    else:
        p.error("give --doc-json, or both --end-index and --revision")

    json.dump(build_requests(entry, end_index, revision, tab_id, a.doc_id),
              sys.stdout, ensure_ascii=False, indent=1)
    print()


if __name__ == "__main__":
    main()
