import os
import unittest
from unittest import mock

from optgrove import OptionError, Parser


def make(environ=None):
    parser = Parser("tool", environ=environ)
    parser.add_option("output", "o", value=True, default="out", env="TOOL_OUTPUT", help="where to write")
    parser.add_option("color", "c", env="TOOL_COLOR")
    parser.add_option("level", value=True, default="1")
    parser.add_option("quiet", env="TOOL_QUIET", default=True)
    return parser


class EnvDefaults(unittest.TestCase):
    def test_the_variable_is_used_when_the_option_is_absent(self):
        values, _ = make({"TOOL_OUTPUT": "from-env"}).parse([])
        self.assertEqual(values["output"], "from-env")

    def test_the_command_line_wins_over_the_variable(self):
        values, _ = make({"TOOL_OUTPUT": "from-env", "TOOL_COLOR": "0"}).parse(["-o", "from-argv", "--color"])
        self.assertEqual(values["output"], "from-argv")
        self.assertIs(values["color"], True)

    def test_the_default_is_used_when_the_variable_is_unset_or_empty(self):
        values, _ = make({}).parse([])
        self.assertEqual(values["output"], "out")
        self.assertIs(values["color"], False)
        values, _ = make({"TOOL_OUTPUT": "", "TOOL_QUIET": ""}).parse([])
        self.assertEqual(values["output"], "out")
        self.assertIs(values["quiet"], True)

    def test_flags_read_true_and_false_words(self):
        for word in ("1", "true", "yes", "on", "TRUE", " Yes "):
            values, _ = make({"TOOL_COLOR": word}).parse([])
            self.assertIs(values["color"], True, word)
        for word in ("0", "false", "no", "off", "Off", " NO\n"):
            values, _ = make({"TOOL_QUIET": word}).parse([])
            self.assertIs(values["quiet"], False, word)

    def test_a_bad_flag_word_is_reported(self):
        with self.assertRaises(OptionError) as caught:
            make({"TOOL_COLOR": "maybe"}).parse([])
        self.assertEqual(str(caught.exception), "environment variable TOOL_COLOR: invalid value 'maybe'")

    def test_os_environ_is_read_at_parse_time(self):
        parser = make()
        with mock.patch.dict(os.environ, {"TOOL_OUTPUT": "first"}):
            self.assertEqual(parser.parse([])[0]["output"], "first")
        with mock.patch.dict(os.environ, {"TOOL_OUTPUT": "second"}):
            self.assertEqual(parser.parse([])[0]["output"], "second")

    def test_usage_shows_the_variable(self):
        usage = make({}).usage()
        self.assertIn("  -o, --output OUTPUT  where to write [env: TOOL_OUTPUT]\n", usage)
        self.assertIn("  -c, --color          [env: TOOL_COLOR]\n", usage)
        self.assertIn("  --level LEVEL\n", usage)

    def test_the_settings_are_kept(self):
        environ = {"A": "b"}
        parser = make(environ)
        self.assertIs(parser.environ, environ)
        self.assertEqual(parser.options[0].env, "TOOL_OUTPUT")
        self.assertIsNone(parser.options[2].env)

    def test_options_without_env_ignore_the_environment(self):
        values, _ = make({"LEVEL": "9", "TOOL_LEVEL": "9"}).parse([])
        self.assertEqual(values["level"], "1")


if __name__ == "__main__":
    unittest.main()
