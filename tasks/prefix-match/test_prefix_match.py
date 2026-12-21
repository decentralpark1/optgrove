import unittest

from optgrove import OptionError, Parser


def make(**settings):
    parser = Parser("tool", **settings)
    parser.add_option("verbose", "v")
    parser.add_option("version")
    parser.add_option("output", "o", value=True)
    parser.add_option("ver")
    parser.add_option("dry-run")
    return parser


class PrefixMatch(unittest.TestCase):
    def test_a_unique_prefix_matches(self):
        values, rest = make().parse(["--verb", "--out", "file", "--dry", "x"])
        self.assertIs(values["verbose"], True)
        self.assertEqual(values["output"], "file")
        self.assertIs(values["dry_run"], True)
        self.assertIs(values["version"], False)
        self.assertEqual(rest, ["x"])

    def test_a_prefix_with_equals_works(self):
        values, _ = make().parse(["--o=file"])
        self.assertEqual(values["output"], "file")

    def test_a_full_name_wins_over_longer_names(self):
        values, _ = make().parse(["--ver"])
        self.assertIs(values["ver"], True)
        self.assertIs(values["verbose"], False)
        self.assertIs(values["version"], False)

    def test_an_ambiguous_prefix_is_reported(self):
        with self.assertRaises(OptionError) as caught:
            make().parse(["--ve"])
        self.assertEqual(str(caught.exception), "ambiguous option: --ve (could be --verbose, --version, --ver)")

    def test_an_unknown_name_is_still_unknown(self):
        with self.assertRaises(OptionError) as caught:
            make().parse(["--verbosity"])
        self.assertTrue(str(caught.exception).startswith("unknown option: --verbosity"))

    def test_the_empty_prefix_does_not_match(self):
        parser = Parser("tool")
        parser.add_option("only", value=True)
        with self.assertRaises(OptionError) as caught:
            parser.parse(["--=x"])
        self.assertTrue(str(caught.exception).startswith("unknown option: --"))

    def test_messages_use_the_full_name(self):
        with self.assertRaises(OptionError) as caught:
            make().parse(["--out"])
        self.assertEqual(str(caught.exception), "option --output needs a value")
        with self.assertRaises(OptionError) as caught:
            make().parse(["--verb=1"])
        self.assertEqual(str(caught.exception), "option --verbose takes no value")

    def test_abbrev_false_turns_it_off(self):
        parser = make(abbrev=False)
        self.assertIs(parser.abbrev, False)
        with self.assertRaises(OptionError) as caught:
            parser.parse(["--verb"])
        self.assertTrue(str(caught.exception).startswith("unknown option: --verb"))
        values, _ = parser.parse(["--verbose"])
        self.assertIs(values["verbose"], True)
        self.assertIs(make().abbrev, True)


if __name__ == "__main__":
    unittest.main()
