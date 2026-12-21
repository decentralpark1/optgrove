import unittest

from optgrove import Option, OptionError, Parser


def make():
    parser = Parser("tool")
    parser.add_option("include", "I", value=True, multiple=True)
    parser.add_option("verbose", "v", multiple=True)
    parser.add_option("output", "o", value=True)
    parser.add_option("force", "f")
    return parser


class RepeatOptions(unittest.TestCase):
    def test_values_are_collected_in_order(self):
        values, rest = make().parse(["--include", "a", "x", "--include=b", "-I", "c"])
        self.assertEqual(values["include"], ["a", "b", "c"])
        self.assertEqual(rest, ["x"])

    def test_one_value_is_still_a_list(self):
        values, _ = make().parse(["-I", "only"])
        self.assertEqual(values["include"], ["only"])

    def test_not_given_is_an_empty_list(self):
        parser = make()
        first, _ = parser.parse([])
        second, _ = parser.parse([])
        self.assertEqual(first["include"], [])
        first["include"].append("changed")
        self.assertEqual(second["include"], [])
        third, _ = parser.parse([])
        self.assertEqual(third["include"], [])

    def test_a_flag_is_counted(self):
        values, _ = make().parse(["-v", "--verbose", "-v"])
        self.assertEqual(values["verbose"], 3)
        self.assertIsInstance(values["verbose"], int)
        self.assertNotIsInstance(values["verbose"], bool)

    def test_a_flag_not_given_is_zero(self):
        values, _ = make().parse([])
        self.assertEqual(values["verbose"], 0)
        self.assertNotIsInstance(values["verbose"], bool)

    def test_a_default_is_refused(self):
        with self.assertRaises(OptionError):
            Option("include", value=True, multiple=True, default=["a"])
        with self.assertRaises(OptionError):
            Parser("tool").add_option("verbose", multiple=True, default=True)

    def test_usage_shows_the_dots(self):
        usage = make().usage()
        self.assertIn("  -I, --include INCLUDE ...\n", usage)
        self.assertIn("  -v, --verbose ...\n", usage)
        self.assertIn("  -o, --output OUTPUT\n", usage)

    def test_the_setting_is_kept(self):
        parser = make()
        self.assertIs(parser.options[0].multiple, True)
        self.assertIs(parser.options[2].multiple, False)

    def test_other_options_are_unchanged(self):
        values, _ = make().parse(["-o", "a", "-o", "b", "-f", "-f"])
        self.assertEqual(values["output"], "b")
        self.assertIs(values["force"], True)


if __name__ == "__main__":
    unittest.main()
