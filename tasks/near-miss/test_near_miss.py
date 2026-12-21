import unittest

from optgrove import OptionError, Parser, closest


def make():
    parser = Parser("tool")
    parser.add_option("color", "c")
    parser.add_option("count", value=True)
    parser.add_option("output", "o", value=True)
    return parser


class NearMiss(unittest.TestCase):
    def test_closest_finds_a_near_name(self):
        names = ["color", "count", "output"]
        self.assertEqual(closest("colour", names), "color")
        self.assertEqual(closest("coler", names), "color")
        self.assertEqual(closest("outpt", names), "output")

    def test_closest_returns_none_when_nothing_is_near(self):
        self.assertIsNone(closest("verbose", ["color", "count", "output"]))
        self.assertIsNone(closest("color", []))

    def test_the_first_of_equally_near_names_wins(self):
        self.assertEqual(closest("cat", ["cot", "cut"]), "cot")
        self.assertEqual(closest("cat", ["cut", "cot"]), "cut")
        self.assertEqual(closest("cat", ["coat", "cab"]), "coat")

    def test_the_nearest_name_wins(self):
        self.assertEqual(closest("colr", ["cool", "color"]), "color")

    def test_distance_must_be_less_than_the_length_of_the_name(self):
        self.assertIsNone(closest("ab", ["cd"]))
        self.assertIsNone(closest("a", ["b"]))
        self.assertEqual(closest("ab", ["ac"]), "ac")

    def test_an_unknown_long_option_suggests_a_name(self):
        with self.assertRaises(OptionError) as caught:
            make().parse(["--colour"])
        self.assertEqual(str(caught.exception), "unknown option: --colour (did you mean --color?)")
        with self.assertRaises(OptionError) as caught:
            make().parse(["--outptu=x"])
        self.assertEqual(str(caught.exception), "unknown option: --outptu (did you mean --output?)")

    def test_the_suggestion_attribute_is_set(self):
        with self.assertRaises(OptionError) as caught:
            make().parse(["--cuont", "3"])
        self.assertEqual(caught.exception.suggestion, "--count")

    def test_no_suggestion_when_nothing_is_near(self):
        with self.assertRaises(OptionError) as caught:
            make().parse(["--verbose"])
        self.assertEqual(str(caught.exception), "unknown option: --verbose")
        self.assertIsNone(caught.exception.suggestion)

    def test_other_errors_have_no_suggestion(self):
        with self.assertRaises(OptionError) as caught:
            make().parse(["-x"])
        self.assertIsNone(caught.exception.suggestion)
        with self.assertRaises(OptionError) as caught:
            make().parse(["--count"])
        self.assertIsNone(caught.exception.suggestion)
        self.assertIsNone(OptionError("anything").suggestion)


if __name__ == "__main__":
    unittest.main()
