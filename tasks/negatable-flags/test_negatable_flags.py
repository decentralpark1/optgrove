import unittest

from optgrove import Option, OptionError, Parser


def make():
    parser = Parser("tool")
    parser.add_option("color", "c", negatable=True, default=True)
    parser.add_option("cache", negatable=True)
    parser.add_option("verbose", "v")
    parser.add_option("no-wrap")
    return parser


class NegatableFlags(unittest.TestCase):
    def test_no_turns_a_default_on_flag_off(self):
        values, _ = make().parse([])
        self.assertIs(values["color"], True)
        values, _ = make().parse(["--no-color"])
        self.assertIs(values["color"], False)

    def test_the_last_one_wins(self):
        values, _ = make().parse(["--no-color", "--color"])
        self.assertIs(values["color"], True)
        values, _ = make().parse(["--cache", "--no-cache"])
        self.assertIs(values["cache"], False)

    def test_the_short_form_turns_it_on(self):
        values, _ = make().parse(["--no-color", "-c"])
        self.assertIs(values["color"], True)

    def test_a_value_is_refused(self):
        with self.assertRaises(OptionError):
            make().parse(["--no-color=1"])
        with self.assertRaises(OptionError):
            make().parse(["--color=1"])

    def test_usage_shows_the_no_form(self):
        usage = make().usage()
        self.assertIn("  -c, --[no-]color\n", usage)
        self.assertIn("  --[no-]cache\n", usage)
        self.assertIn("  -v, --verbose\n", usage)

    def test_colliding_names_are_refused(self):
        parser = make()
        with self.assertRaises(OptionError):
            parser.add_option("no-color")
        with self.assertRaises(OptionError):
            parser.add_option("wrap", negatable=True)
        parser.add_option("wrap")

    def test_not_for_value_options(self):
        with self.assertRaises(OptionError):
            Option("level", value=True, negatable=True)

    def test_the_setting_is_kept(self):
        parser = make()
        self.assertIs(parser.options[0].negatable, True)
        self.assertIs(parser.options[2].negatable, False)

    def test_flags_that_are_not_negatable_are_unchanged(self):
        with self.assertRaises(OptionError) as caught:
            make().parse(["--no-verbose"])
        self.assertTrue(str(caught.exception).startswith("unknown option: --no-verbose"))
        values, _ = make().parse(["--no-wrap"])
        self.assertIs(values["no_wrap"], True)


if __name__ == "__main__":
    unittest.main()
