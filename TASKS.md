# Tasks

Each item is independent and has its own checker, `tasks/<slug>/check.yml`: every existing test plus the acceptance tests in that folder, run with `python check.py <slug>` at base commit `3f3b15c`. Each item states its terms in its issue. Nobody reviews or approves the result.

## 1. Options that can be given more than once

Slug: `repeat-options`

Tools need `-I a -I b` to collect both directories and `-vvv`-style counting
(`-v -v -v` here). Today the last value silently wins.

`Option` (and so `add_option`) accepts `multiple=False`. With `multiple=True`:

- A value option collects every value it is given into a list, in the order
  given. When it is not given at all the result is `[]`. Each call to `parse`
  returns a new list.
- A flag counts how many times it is given. The result is an `int`, `0` when
  it is not given.
- `default` cannot be combined with it: passing a `default` other than `None`
  raises `OptionError`.
- In usage text the option's spelling ends with ` ...`, for example
  `-I, --include INCLUDE ...` and `-v, --verbose ...`.

The setting is kept as `option.multiple`. Options without it behave as before:
the last value wins and a flag is `True` or `False`.

Acceptance tests (`tasks/repeat-options/test_repeat_options.py`):

- `values are collected in order`, through the long form, `=` and the short form.
- `not given is an empty list`, and two parses do not share a list.
- `a flag is counted`, and is `0` when absent.
- `a default is refused`.
- `usage shows the dots`.
- `other options are unchanged`.

## 2. Short options written together

Slug: `short-clusters`

`-xvf archive.tar` is how people type short options. Today any single-dash
argument longer than two characters is an error.

An argument that starts with one `-` and has more than one character after it
is read letter by letter, left to right:

- A letter that is a flag turns that flag on, and reading goes on with the
  next letter.
- A letter that is a value option ends the cluster. If characters remain in
  the argument, they are its value, taken as written (`-oout.txt`,
  `-vofile`). If none remain, the next argument is its value (`-vo file`);
  if there is no next argument, `OptionError` is raised with the message
  `option -o needs a value`.
- A letter that is not a short option raises `OptionError` with the message
  `unknown option: -x`, where `x` is that letter.

`-` alone is still an argument, `--` still ends the options, and long options
are unchanged.

Acceptance tests (`tasks/short-clusters/test_short_clusters.py`):

- `flags together`: `-ab` and `-abc`.
- `value attached`: `-ofile`.
- `flags then a value`: `-vofile` and `-vo file`.
- `the rest of the cluster is the value`, even when it holds option letters.
- `an unknown letter is named in the error`.
- `a value option at the end with nothing after it`.
- `single letters and long options are unchanged`.

## 3. Flags that can be turned off with `--no-`

Slug: `negatable-flags`

A flag whose default is on needs a way to be turned off, and a script that
appends arguments needs the last word. Today a flag can only be turned on.

`Option` (and so `add_option`) accepts `negatable=False`. With
`negatable=True` on a flag named `NAME`:

- `--no-NAME` sets it to `False` and `--NAME` sets it to `True`. When both
  appear, the last one wins. The short form sets it to `True`.
- `--no-NAME=anything` raises `OptionError`, as `--NAME=anything` does.
- In usage text the long form is written `--[no-]NAME`, for example
  `-c, --[no-]color`.
- The parser refuses names that would collide: adding an option named
  `no-NAME` when a negatable `NAME` exists, or a negatable `NAME` when an
  option named `no-NAME` exists, raises `OptionError`.

`negatable=True` on an option that takes a value raises `OptionError`. The
setting is kept as `option.negatable`. For a flag that is not negatable,
`--no-NAME` is an unknown option as before, and an ordinary option may still
be named `no-something`.

Acceptance tests (`tasks/negatable-flags/test_negatable_flags.py`):

- `--no-NAME turns a default-on flag off`.
- `the last one wins`, in both orders.
- `the short form turns it on`.
- `a value is refused`.
- `usage shows --[no-]NAME`.
- `colliding names are refused`, in both orders.
- `not for value options`.
- `flags that are not negatable are unchanged`.

## 4. Convert option values with `type`

Slug: `value-types`

Every value comes back as a string today, so each caller converts `--count`
and `--ratio` by hand and writes its own error message.

`Option` (and so `add_option`) accepts `type=None`. When a callable is given,
each value read from the command line is passed to it as a string and the
result is stored.

- If the callable raises `ValueError`, parsing fails with `OptionError` and
  the message `option --NAME: invalid value 'TEXT'`, where `NAME` is the
  option's long name (also when the short form was used) and `'TEXT'` is the
  `repr` of the string that was given.
- The `default` is stored as it was given. It is not passed to the callable.
- `type` on a flag raises `OptionError`.

The setting is kept as `option.type`. Options without it still return strings.

Acceptance tests (`tasks/value-types/test_value_types.py`):

- `int and float values`, through the long form, `=` and the short form.
- `any callable works`.
- `a bad value is reported`, with the exact message.
- `the short form reports the long name`.
- `the default is not converted`.
- `not for flags`.
- `options without a type are unchanged`.

## 5. Restrict an option to a set of choices

Slug: `value-choices`

`--format` takes `json` or `text` and nothing else. Today any string is
accepted and the mistake shows up later, somewhere else.

`Option` (and so `add_option`) accepts `choices=None`. When a sequence of
strings is given:

- A value from the command line that is not one of them raises `OptionError`
  with the message `option --NAME: invalid choice 'TEXT' (choose from A, B)`,
  where `NAME` is the option's long name, `'TEXT'` is the `repr` of the value
  given, and the choices are listed in the order they were defined, joined
  with `, `.
- In usage text the placeholder for the value is the choices in braces,
  joined with commas and no spaces: `--format {json,text}`.
- The `default` is not checked against the choices.
- `choices` on a flag raises `OptionError`, and so does an empty sequence.

The setting is kept as `option.choices`, a tuple. Matching is exact and
case-sensitive.

Acceptance tests (`tasks/value-choices/test_value_choices.py`):

- `a listed value is accepted`, through the long form, `=` and the short form.
- `another value is reported`, with the exact message.
- `matching is case-sensitive`.
- `usage shows the choices`.
- `the default is not checked`.
- `choices are kept as a tuple`.
- `not for flags, and not empty`.
- `options without choices are unchanged`.

## 6. Read option defaults from environment variables

Slug: `env-defaults`

Settings such as an output directory are usually exported once and overridden
on the command line when needed. Today the only fallback is a fixed `default`.

`Option` (and so `add_option`) accepts `env=None`, the name of an environment
variable. `Parser` accepts `environ=None`, the mapping to read variables from;
when it is `None`, `os.environ` is read each time `parse` is called.

For an option with `env`, the value is taken from the first of these that
applies: the command line, the environment variable, the `default`.

- A variable that is not set, or is set to the empty string, does not apply.
- For a value option the variable's text is the value.
- For a flag the text is read without regard to case and with surrounding
  whitespace removed: `1`, `true`, `yes` and `on` mean `True`; `0`, `false`,
  `no` and `off` mean `False`. Anything else raises `OptionError` with the
  message `environment variable NAME: invalid value 'TEXT'`, where `'TEXT'`
  is the `repr` of the variable's text as it was set.
- In usage text the option's help is followed by `[env: NAME]`, separated
  from the help by one space when there is help.

The setting is kept as `option.env`, and the mapping as `parser.environ`.

Acceptance tests (`tasks/env-defaults/test_env_defaults.py`):

- `the variable is used when the option is absent`.
- `the command line wins over the variable`.
- `the default is used when the variable is unset or empty`.
- `flags read true and false words`.
- `a bad flag word is reported`, with the exact message.
- `os.environ is read at parse time` when no mapping is given.
- `usage shows the variable`, with and without help.
- `options without env ignore the environment`.

## 7. Accept unique prefixes of long option names

Slug: `prefix-match`

`--verb` for `--verbose` saves typing at a prompt. Today a long option must be
written out in full.

A long option written on the command line matches an option when it is that
option's full name, or when it is a prefix of exactly one option's name.

- A full name always wins: with `ver` and `verbose` defined, `--ver` is `ver`.
- A prefix of more than one name, and no full name, raises `OptionError` with
  the message `ambiguous option: --TEXT (could be --A, --B)`, listing every
  matching option in the order they were added.
- A prefix of no name raises the same `unknown option: --TEXT` error as before.
- The empty prefix never matches: `--=x` is an unknown option.
- The `=` form works with a prefix: `--out=file`.
- Messages about a matched option use its full name, for example
  `option --output needs a value` for `--out` with nothing after it.

`Parser` accepts `abbrev=True`. With `abbrev=False` only full names match, as
before. The setting is kept as `parser.abbrev`. Short options are unchanged.

Acceptance tests (`tasks/prefix-match/test_prefix_match.py`):

- `a unique prefix matches`, for a flag and for a value option.
- `a prefix with = works`.
- `a full name wins over longer names`.
- `an ambiguous prefix is reported`, with the exact message.
- `an unknown name is still unknown`.
- `the empty prefix does not match`.
- `messages use the full name`.
- `abbrev=False turns it off`.

## 8. Suggest the closest option for a mistyped name

Slug: `near-miss`

`unknown option: --colour` leaves the user to find `--color` in the help
text. Today the error never says what was probably meant.

The package exports `closest(name, names)`. It returns the entry of `names`
with the smallest edit distance to `name`, or `None` when no entry is close.
The edit distance is the smallest number of single-character insertions,
deletions and substitutions that turn one string into the other. An entry is
close when its distance is at most 2 and also less than the length of `name`.
When several entries share the smallest distance, the one that comes first in
`names` is returned. Comparison is case-sensitive.

When a long option on the command line is unknown and
`closest(typed_name, option_names)` finds an option, where `option_names` are
the long names in the order they were added:

- the message is `unknown option: --TEXT (did you mean --NAME?)`;
- the raised error's `suggestion` attribute is `"--NAME"`.

Otherwise the message stays `unknown option: --TEXT`. `suggestion` is `None`
on every other `OptionError`, including those for unknown short options.

Acceptance tests (`tasks/near-miss/test_near_miss.py`):

- `closest finds a near name`: one substitution, one insertion, one deletion.
- `closest returns None when nothing is near`.
- `the first of equally near names wins`.
- `distance must be less than the length of the name`.
- `an unknown long option suggests a name`, with the exact message.
- `the suggestion attribute is set`.
- `no suggestion when nothing is near`.
- `other errors have no suggestion`.
