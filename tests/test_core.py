import unittest

from shortener import codec
from shortener.store import LinkStore, StoreError


class CodecTests(unittest.TestCase):
    def test_roundtrip(self):
        for n in (0, 1, 61, 62, 12345, 10**9):
            self.assertEqual(codec.decode(codec.encode(n)), n)

    def test_known_values(self):
        self.assertEqual(codec.encode(0), "0")
        self.assertEqual(codec.encode(62), "10")

    def test_bad_input(self):
        with self.assertRaises(ValueError):
            codec.encode(-1)
        with self.assertRaises(ValueError):
            codec.decode("a!b")


class StoreTests(unittest.TestCase):
    def setUp(self):
        self.s = LinkStore()

    def test_create_and_resolve_counts_clicks(self):
        code = self.s.create("https://example.com/page")
        self.assertEqual(self.s.resolve(code), "https://example.com/page")
        self.s.resolve(code)
        self.assertEqual(self.s.stats(code)["clicks"], 2)

    def test_codes_are_unique(self):
        a = self.s.create("https://a.example")
        b = self.s.create("https://b.example")
        self.assertNotEqual(a, b)

    def test_alias(self):
        self.assertEqual(self.s.create("https://a.example", alias="mine"), "mine")
        with self.assertRaises(StoreError):
            self.s.create("https://b.example", alias="mine")

    def test_rejects_bad_url_and_alias(self):
        with self.assertRaises(StoreError):
            self.s.create("javascript:alert(1)")
        with self.assertRaises(StoreError):
            self.s.create("https://a.example", alias="x")

    def test_missing_and_delete(self):
        self.assertIsNone(self.s.resolve("nope"))
        code = self.s.create("https://a.example")
        self.assertTrue(self.s.delete(code))
        self.assertFalse(self.s.delete(code))


if __name__ == "__main__":
    unittest.main()
