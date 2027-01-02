import unittest

from prototype import sources


class Sources(unittest.TestCase):
    def test_every_linked_paper_is_on_the_page(self):
        missing = sources.unlisted()
        self.assertFalse(missing, "Run python prototype/sources.py to add them")

    def test_page_matches_the_list_and_documents(self):
        self.assertFalse(sources.stale(), "Run python prototype/sources.py")


if __name__ == "__main__":
    unittest.main()
