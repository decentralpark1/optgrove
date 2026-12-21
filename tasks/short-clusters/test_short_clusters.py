import unittest

from optgrove import OptionError, Parser


def make():
    parser = Parser("tool")
    parser.add_option("all", "a")
    parser.add_option("brief", "b")
    parser.add_option("check", "c")
    parser.add_option("verbose", "v")
    parser.add_option("output", "o", value=True)
    return parser


class ShortClusters(unittest.TestCase):
    def test_flags_together(self):
        values, rest = make().parse(["-ab", "x"])
        self.assertEqual((values["all"], values["brief"], values["check"]), (True, True, False))
        self.assertEqual(rest, ["x"])
        values, _ = make().parse(["-cba"])
        self.assertEqual((values["all"], values["brief"], values["check"]), (True, True, True))

    def test_value_attached(self):
        values, rest = make().parse(["-oout.txt", "x"])
        self.assertEqual(values["output"], "out.txt")
        self.assertEqual(rest, ["x"])

    def test_flags_then_an_attached_value(self):
        values, _ = make().parse(["-vofile"])
        self.assertIs(values["verbose"], True)
        self.assertEqual(values["output"], "file")

    def test_flags_then_a_value_in_the_next_argument(self):
        values, rest = make().parse(["-vo", "file", "x"])
        self.assertIs(values["verbose"], True)
        self.assertEqual(values["output"], "file")
        self.assertEqual(rest, ["x"])

    def test_the_rest_of_the_cluster_is_the_value(self):
        values, _ = make().parse(["-oab"])
        self.assertEqual(values["output"], "ab")
        self.assertIs(values["all"], False)
        self.assertIs(values["brief"], False)

    def test_an_unknown_letter_is_named(self):
        with self.assertRaises(OptionError) as caught:
            make().parse(["-axb"])
        self.assertEqual(str(caught.exception), "unknown option: -x")

    def test_a_value_option_at_the_end_with_nothing_after_it(self):
        with self.assertRaises(OptionError) as caught:
            make().parse(["-vo"])
        self.assertEqual(str(caught.exception), "option -o needs a value")

    def test_single_letters_and_long_options_are_unchanged(self):
        values, rest = make().parse(["-a", "--brief", "-o", "f", "--", "-ab"])
        self.assertEqual((values["all"], values["brief"], values["output"]), (True, True, "f"))
        self.assertEqual(rest, ["-ab"])
        _, rest = make().parse(["-"])
        self.assertEqual(rest, ["-"])


if __name__ == "__main__":
    unittest.main()
