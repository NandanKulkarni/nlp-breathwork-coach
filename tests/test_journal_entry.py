"""Tests for skills/nlp-coach/scripts/journal_entry.py.

Simulates a Google Doc body as a UTF-16 string so the computed ranges can be
checked against the text they should cover. Run: python3 -m unittest discover tests
"""

import json
import pathlib
import subprocess
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills" / "nlp-coach" / "scripts" / "journal_entry.py"
sys.path.insert(0, str(SCRIPT.parent))

import journal_entry as je  # noqa: E402


class FakeDoc:
    """Body text as UTF-16 code units; index 0 is the section break."""

    def __init__(self, text):
        self.units = "\x00".encode("utf-16-le") + text.encode("utf-16-le")

    @property
    def end_index(self):
        return len(self.units) // 2

    def insert(self, index, text):
        b = index * 2
        self.units = self.units[:b] + text.encode("utf-16-le") + self.units[b:]

    def slice(self, start, end):
        return self.units[start * 2:end * 2].decode("utf-16-le")


ENTRY = {
    "date": "2026-12-20",
    "session": "Breathe",
    "fields": [
        ["Focus", "Nerves before Friday's interview"],
        ["Before", "7/10"],
        ["Techniques", ["Physiological sigh", "Resource anchor"]],
        ["Empty", ""],
        ["Noticed", "line one\nline two"],
        ["After", "3/10 🙂"],
    ],
}


def apply(doc, args):
    styled = {"heading": None, "body": None, "bold": [], "reset": None}
    for r in args["requests"]:
        if "insertText" in r:
            doc.insert(r["insertText"]["location"]["index"], r["insertText"]["text"])
        elif "updateParagraphStyle" in r:
            p = r["updateParagraphStyle"]
            span = doc.slice(p["range"]["startIndex"], p["range"]["endIndex"])
            if p["paragraphStyle"].get("namedStyleType") == "HEADING_3":
                styled["heading"] = span
            elif p["paragraphStyle"].get("namedStyleType") == "NORMAL_TEXT":
                styled["body"] = span
        elif "updateTextStyle" in r:
            t = r["updateTextStyle"]
            span = doc.slice(t["range"]["startIndex"], t["range"]["endIndex"])
            if t["textStyle"].get("bold"):
                styled["bold"].append(span)
            else:
                styled["reset"] = span
    return styled


class JournalEntryTests(unittest.TestCase):
    def setUp(self):
        self.doc = FakeDoc("Title\nIntro paragraph.\nEntries\n")

    def test_ranges_cover_the_right_text(self):
        args = je.build_requests(ENTRY, self.doc.end_index, "rev-1")
        s = apply(self.doc, args)
        self.assertEqual(s["heading"], "2026-12-20 | Breathe\n")
        self.assertEqual(s["bold"], ["Focus:", "Before:", "Techniques:", "Noticed:", "After:"])
        self.assertTrue(s["body"].startswith("Focus: Nerves"))
        self.assertTrue(s["body"].endswith("After: 3/10 🙂\n"))
        self.assertEqual(s["reset"], s["body"][:-1])
        # Existing content untouched, document still ends with one newline.
        text = self.doc.slice(1, self.doc.end_index)
        self.assertTrue(text.startswith("Title\nIntro paragraph.\nEntries\n2026-12-20"))
        self.assertTrue(text.endswith("🙂\n"))

    def test_lists_and_newlines_are_flattened_and_empty_fields_dropped(self):
        args = je.build_requests(ENTRY, self.doc.end_index, "rev-1")
        inserted = args["requests"][0]["insertText"]["text"]
        self.assertIn("Techniques: Physiological sigh; Resource anchor", inserted)
        self.assertIn("Noticed: line one line two", inserted)
        self.assertNotIn("Empty", inserted)

    def test_second_entry_appends_after_first(self):
        apply(self.doc, je.build_requests(ENTRY, self.doc.end_index, "rev-1"))
        second = {"date": "2026-12-21", "session": "Check-in", "fields": [["Focus", "Sleep"]]}
        s = apply(self.doc, je.build_requests(second, self.doc.end_index, "rev-2"))
        self.assertEqual(s["heading"], "2026-12-21 | Check-in\n")
        self.assertEqual(s["body"], "Focus: Sleep\n")

    def test_write_control_and_tab_id(self):
        args = je.build_requests(ENTRY, 100, "rev-9", tab_id="t.0", doc_id="DOC")
        self.assertEqual(args["documentId"], "DOC")
        self.assertEqual(args["writeControl"], {"requiredRevisionId": "rev-9"})
        self.assertEqual(args["requests"][0]["insertText"]["location"], {"index": 99, "tabId": "t.0"})

    def test_extract_doc_position_from_connector_result(self):
        result = {"content": {"revisionId": "R", "tabs": [{
            "tabProperties": {"tabId": "t.0"},
            "documentTab": {"body": {"content": [{"endIndex": 1}, {"endIndex": 455}]}},
        }]}}
        self.assertEqual(je.extract_doc_position(result), (455, "R", "t.0"))
        bare = {"revisionId": "R", "body": {"content": [{"endIndex": 1}, {"endIndex": 9}]}}
        self.assertEqual(je.extract_doc_position(bare), (9, "R", None))

    def test_cli_with_stdin(self):
        out = subprocess.run(
            [sys.executable, str(SCRIPT), "--entry", "-", "--end-index", "455", "--revision", "R"],
            input=json.dumps(ENTRY), capture_output=True, text=True, check=True,
        ).stdout
        self.assertEqual(json.loads(out)["requests"][0]["insertText"]["location"]["index"], 454)


if __name__ == "__main__":
    unittest.main()
