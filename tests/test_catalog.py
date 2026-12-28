import json
from pathlib import Path
import tempfile
import unittest

from catalog import Catalog, CatalogError, EmptyQuery, InvalidSelection


ROOT = Path(__file__).resolve().parents[1]


class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.catalog = Catalog(Path(self.temp.name) / "test.sqlite3")
        self.catalog.import_json(ROOT / "data" / "sample_catalog.json")

    def test_search_all_four_fields(self):
        for query, expected in [
            ("  ACCESSIBLE  ", "B001"),
            ("sommerville", "B002"),
            ("interface design", "B003"),
            ("9780000000004", "B004"),
        ]:
            with self.subTest(query=query):
                results, total = self.catalog.search(query)
                self.assertEqual(results[0].id, expected)
                self.assertGreaterEqual(total, 1)

    def test_unicode_normalization(self):
        self.assertEqual(self.catalog.search("ＡＣＣＥＳＳＩＢＬＥ")[0][0].id, "B001")

    def test_chinese_search_and_original_fields(self):
        results, total = self.catalog.search("无障碍")
        self.assertEqual(total, 2)
        self.assertEqual([book.id for book in results], ["B001", "B004"])
        self.assertEqual(self.catalog.search("计算机科学")[1], 2)
        book = self.catalog.search("数据库")[0][0].public()
        self.assertEqual(book["title"], "Database Systems")
        self.assertEqual(book["title_zh"], "数据库系统")
        self.assertEqual(book["subject_zh"], "计算机科学")

    def test_empty_and_long_query(self):
        with self.assertRaises(EmptyQuery):
            self.catalog.search("  ")
        with self.assertRaisesRegex(CatalogError, "too long"):
            self.catalog.search("x" * 121)

    def test_no_results_and_missing_record_differ(self):
        self.assertEqual(self.catalog.search("no-such-title"), ([], 0))
        with self.assertRaises(InvalidSelection):
            self.catalog.get("no-such-id")

    def test_details_and_availability(self):
        book = self.catalog.get("B002")
        self.assertEqual(book.availability, "0 available of 2 total")
        self.assertEqual(book.public()["title"], "Software Engineering")

    def test_import_rejects_invalid_row_without_mutation(self):
        path = Path(self.temp.name) / "invalid.json"
        data = json.loads(
            (ROOT / "data" / "sample_catalog.json").read_text(encoding="utf-8")
        )
        data[1]["available_copies"] = 99
        path.write_text(json.dumps(data), encoding="utf-8")
        with self.assertRaisesRegex(CatalogError, "Row 2"):
            self.catalog.import_json(path)
        self.assertEqual(self.catalog.get("B002").available_copies, 0)

    def test_import_rejects_duplicate_id(self):
        path = Path(self.temp.name) / "duplicate.json"
        data = json.loads(
            (ROOT / "data" / "sample_catalog.json").read_text(encoding="utf-8")
        )
        data.append(data[0])
        path.write_text(json.dumps(data), encoding="utf-8")
        with self.assertRaisesRegex(CatalogError, "duplicate ID"):
            self.catalog.import_json(path)

    def test_import_update_is_atomic(self):
        path = Path(self.temp.name) / "update.json"
        data = json.loads(
            (ROOT / "data" / "sample_catalog.json").read_text(encoding="utf-8")
        )[:1]
        data[0]["available_copies"] = 1
        path.write_text(json.dumps(data), encoding="utf-8")
        self.assertEqual(self.catalog.import_json(path), 1)
        self.assertEqual(self.catalog.get("B001").available_copies, 1)


if __name__ == "__main__":
    unittest.main()
