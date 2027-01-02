import csv
import json
import unittest

from prototype import sources


class Sources(unittest.TestCase):
    def test_every_linked_paper_is_on_the_page(self):
        missing = sources.unlisted()
        self.assertFalse(missing, "Run python prototype/sources.py to add them")

    def test_audit_is_navigable_in_both_directions(self):
        catalog = json.loads((sources.STATIC / "sources.json").read_text())
        tags = {(r["id"], tag) for r in catalog for tag in r.get("screens", [])}
        folder = sources.ROOT.parent / "docs/bibliography"
        with (folder / "audit.tsv").open() as stream:
            rows = list(csv.DictReader(stream, delimiter="\t"))
        self.assertEqual(len(rows), 413 + 41 + 98)
        self.assertEqual(tags, {(r["source"], r["screen"]) for r in rows})
        self.assertTrue(all(r["limitation"] and r["identity"] for r in rows))

    def test_page_matches_the_list_and_documents(self):
        self.assertFalse(sources.stale(), "Run python prototype/sources.py")


if __name__ == "__main__":
    unittest.main()
