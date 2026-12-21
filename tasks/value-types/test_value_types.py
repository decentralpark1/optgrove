import unittest

from optgrove import Option, OptionError, Parser


def make():
    parser = Parser("tool")
    parser.add_option("count", "n", value=True, type=int, default="unset")
    parser.add_option("ratio", value=True, type=float)
    parser.add_option("tags", value=True, type=lambda text: text.split(","))
    parser.add_option("name", value=True)
    parser.add_option("verbose", "v")
    return parser


class ValueTypes(unittest.TestCase):
    def test_int_and_float_values(self):
        values, _ = make().parse(["--count", "3", "--ratio=0.5"])
        self.assertEqual(values["count"], 3)
        self.assertIsInstance(values["count"], int)
        self.assertEqual(values["ratio"], 0.5)
        values, _ = make().parse(["-n", "-7"])
        self.assertEqual(values["count"], -7)

    def test_any_callable_works(self):
        values, _ = make().parse(["--tags", "a,b"])
        self.assertEqual(values["tags"], ["a", "b"])

    def test_a_bad_value_is_reported(self):
        with self.assertRaises(OptionError) as caught:
            make().parse(["--count", "many"])
        self.assertEqual(str(caught.exception), "option --count: invalid value 'many'")
        with self.assertRaises(OptionError) as caught:
            make().parse(["--ratio=half"])
        self.assertEqual(str(caught.exception), "option --ratio: invalid value 'half'")

    def test_the_short_form_reports_the_long_name(self):
        with self.assertRaises(OptionError) as caught:
            make().parse(["-n", "x"])
        self.assertEqual(str(caught.exception), "option --count: invalid value 'x'")

    def test_the_default_is_not_converted(self):
        values, _ = make().parse([])
        self.assertEqual(values["count"], "unset")
        self.assertIsNone(values["ratio"])

    def test_not_for_flags(self):
        with self.assertRaises(OptionError):
            Option("verbose", type=int)

    def test_the_setting_is_kept(self):
        parser = make()
        self.assertIs(parser.options[0].type, int)
        self.assertIsNone(parser.options[3].type)

    def test_options_without_a_type_are_unchanged(self):
        values, _ = make().parse(["--name", "12", "-v"])
        self.assertEqual(values["name"], "12")
        self.assertIs(values["verbose"], True)


if __name__ == "__main__":
    unittest.main()
