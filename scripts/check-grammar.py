#!/usr/bin/env python3
"""Checks that every example in a spec fits the grammar in the same spec.

    scripts/check-grammar.py SPEC.md

It reads the EBNF blocks and the examples (vml and css blocks) of a Markdown file. The specs of VML and VSS use it.
"""

import functools
import html
import re
import sys
import unicodedata
from pathlib import Path

# Which rules an example may follow, and which parts of it have a rule of their own.
WHOLE = {"vml": ["Document", "Fragment"], "css": ["Stylesheet", "RuleBody"]}
PARTS = [
    ("Style", re.compile(r"""\sstyle=(?:"([^"]*)"|'([^']*)')""")),
    ("AttrCall", re.compile(r"(\battr\(.*)", re.S)),
    ("VarCall", re.compile(r"(\bvar\(.*)", re.S)),
]

TOKEN = re.compile(r"""\s*(?:\(\*.*?\*\)\s*)*(?:
      "(?P<double>[^"]*)" | '(?P<single>[^']*)' | /(?P<regex>(?:\\.|\[(?:\\.|[^\]\\])*\]|[^/\\\[])+)/(?P<flags>[is]*)
    | (?P<name>[A-Za-z]\w*) | (?P<sign>[=,|;()\[\]{}?&])
)""", re.X | re.S)


@functools.cache
def characters(category):
    r"""What `\p{L}` and the like stand for, as Python writes it inside of a class. Python has no such names itself."""
    ranges, first = [], None
    for code in range(sys.maxunicode + 2):
        inside = code <= sys.maxunicode and unicodedata.category(chr(code)).startswith(category)
        if inside and first is None:
            first = code
        elif not inside and first is not None:
            ranges.append(f"\\U{first:08x}-\\U{code - 1:08x}")
            first = None
    return "".join(ranges)


def read_grammar(text):
    """Reads EBNF into {name: expression}. An expression is a tuple with its kind first."""
    tokens, position = [], 0
    text = re.sub(r"(?:\s|\(\*(?:(?!\*\)).)*\*\))*\Z", "", text, flags=re.S)
    while position < len(text):
        match = TOKEN.match(text, position)
        if not match:
            raise SystemExit(f"Cannot read the grammar at: {text[position:position + 60]!r}")
        position = match.end()
        if match["name"]:
            tokens.append(("name", match["name"]))
        elif match["sign"]:
            tokens.append((match["sign"],))
        elif match["regex"]:
            flags = sum({"i": re.I, "s": re.S}[flag] for flag in match["flags"])
            pattern = re.sub(r"\\p\{(\w)\}", lambda name: characters(name[1]), match["regex"])
            tokens.append(("regex", re.compile(pattern, flags)))
        else:
            tokens.append(("text", match["double"] if match["double"] is not None else match["single"]))
    tokens.append(("end",))

    index = 0

    def take(kind):
        nonlocal index
        if tokens[index][0] != kind:
            raise SystemExit(f"The grammar needs {kind!r} here: {tokens[max(0, index - 5):index + 2]}")
        index += 1
        return tokens[index - 1]

    def either():
        choices = [sequence()]
        while tokens[index][0] == "|":
            take("|")
            choices.append(sequence())
        return ("either", choices)

    def sequence():
        parts = [part()]
        while tokens[index][0] == ",":
            take(",")
            parts.append(part())
        return ("sequence", parts)

    def part():
        nonlocal index
        kind = tokens[index][0]
        if kind in ("name", "text", "regex"):
            result = take(kind)
        elif kind == "&":
            take("&")
            result = ("follows", part())
        else:
            close = {"(": ")", "[": "]", "{": "}"}.get(kind)
            if not close:
                raise SystemExit(f"The grammar has {kind!r} here: {tokens[max(0, index - 5):index + 2]}")
            take(kind)
            result = ({"(": "group", "[": "optional", "{": "many"}[kind], either())
            take(close)
        if tokens[index][0] == "?":
            take("?")
            result = ("optional", result)
        return result

    rules = {}
    while tokens[index][0] != "end":
        name = take("name")[1]
        take("=")
        if name in rules:
            raise SystemExit(f"The grammar defines {name} twice.")
        rules[name] = either()
        take(";")
    return rules


class Matcher:
    """Finds every position where a rule can end, so the order of alternatives does not matter."""

    def __init__(self, rules, text):
        self.rules, self.text = rules, text
        self.known = {}
        self.furthest = 0

    def ends(self, expression, start):
        kind = expression[0]
        if kind == "text":
            found = {start + len(expression[1])} if self.text.startswith(expression[1], start) else set()
        elif kind == "regex":
            match = expression[1].match(self.text, start)
            found = {match.end()} if match else set()
        elif kind == "name":
            key = (expression[1], start)
            if key not in self.known:
                if expression[1] not in self.rules:
                    raise SystemExit(f"The grammar does not define {expression[1]}.")
                self.known[key] = self.ends(self.rules[expression[1]], start)
            return self.known[key]
        elif kind == "either":
            return set().union(*(self.ends(choice, start) for choice in expression[1]))
        elif kind == "sequence":
            found = {start}
            for part in expression[1]:
                found = set().union(*(self.ends(part, position) for position in found))
        elif kind == "group":
            return self.ends(expression[1], start)
        elif kind == "optional":
            return {start} | self.ends(expression[1], start)
        elif kind == "follows":
            return {start} if self.ends(expression[1], start) else set()
        else:  # many
            found, new = {start}, {start}
            while new:
                new = set().union(*(self.ends(expression[1], position) for position in new)) - found
                found |= new
        self.furthest = max(self.furthest, *found) if found else self.furthest
        return found


def main(path):
    text = Path(path).read_text(encoding="utf-8")
    blocks = [
        (language, body, text.count("\n", 0, start) + 2)
        for language, body, start in (
            (match[1], match[2], match.start()) for match in re.finditer(r"^ *```(\w+)\n(.*?)^ *```", text, re.M | re.S)
        )
    ]
    rules = read_grammar("\n".join(body for language, body, _ in blocks if language == "ebnf"))
    names = {name for rule in rules.values() for name in names_in(rule)}
    missing = sorted(names - rules.keys())
    if missing:
        raise SystemExit(f"The grammar uses these names and does not define them: {', '.join(missing)}")

    sys.setrecursionlimit(20_000)
    checked, problems = 0, []
    for language, body, line in blocks:
        whole = [rule for rule in WHOLE.get(language, []) if rule in rules]
        if not whole:
            continue
        body = body.strip()
        checked += 1
        matchers = [Matcher(rules, body) for _ in whole]
        if not any(len(body) in matcher.ends(("name", rule), 0) for matcher, rule in zip(matchers, whole)):
            reached = max(matcher.furthest for matcher in matchers)
            problems.append((line + body.count("\n", 0, reached), " or ".join(whole), body[reached:].split("\n")[0]))
        for rule, pattern in PARTS:
            if rule not in rules:
                continue
            for match in re.finditer(pattern, body) if rule == "Style" else calls(pattern, body):
                part = html.unescape(next(group for group in match.groups() if group is not None))
                checked += 1
                ends = Matcher(rules, part).ends(("name", rule), 0)
                if len(part) not in ends if rule == "Style" else not ends:
                    problems.append((line + body.count("\n", 0, match.start()), rule, part.split("\n")[0]))

    for line, rule, example in problems:
        print(f"{path}:{line}: does not fit {rule}: {example}")
    print(f"{checked} examples, {len(problems)} that do not fit the grammar")
    return 1 if problems else 0


def calls(pattern, body):
    """Every call in the text, each with the text up to the end."""
    position = 0
    while match := pattern.search(body, position):
        yield match
        position = match.start() + 1


def names_in(expression):
    if expression[0] == "name":
        yield expression[1]
    elif expression[0] in ("either", "sequence"):
        for part in expression[1]:
            yield from names_in(part)
    elif expression[0] not in ("text", "regex"):
        yield from names_in(expression[1])


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    sys.exit(main(sys.argv[1]))
