"""Keep rule patterns cheap to load.

Every Bifrost start compiles every copy of every pattern in the catalog about 20
times, also for opt-in rules that don't run (BrokkAi/bifrost-dev#21659). Two
classes are expensive per compile: Unicode ``\\w`` (about 0.15 ms) and a wide code
point range under ``(?i)`` (about 6 ms).
"""
import json
from pathlib import Path
import re
import unittest

RULES = Path(__file__).resolve().parents[1] / "rules"
MAX_UNICODE_WORD_CLASSES = 40
PATTERN = re.compile(r'(?:text|name|value)/regex\s+("(?:[^"\\]|\\.)*")')
ESCAPE = re.compile(r"\\(.)", re.DOTALL)
WIDE_CLASS = re.compile(r"(\(\?-i:)?(?<!\\)\[[^\]]*\\x\{80\}-\\x\{10FFFF\}[^\]]*\]")


def patterns(source):
    code = "\n".join(line for line in source.splitlines() if not line.lstrip().startswith(";"))
    return [json.loads(match) for match in PATTERN.findall(code)]


def unicode_word_classes(pattern):
    return sum(escape in "wW" for escape in ESCAPE.findall(pattern))


def case_folded_wide_classes(pattern):
    if "(?i" not in pattern:
        return 0
    return sum(not match.group(1) for match in WIDE_CLASS.finditer(pattern))


class RulePatternTests(unittest.TestCase):
    def test_rules_do_not_repeat_the_unicode_word_class(self):
        for path in sorted(RULES.rglob("*.rqlp")):
            count = sum(map(unicode_word_classes, patterns(path.read_text())))
            with self.subTest(rule=str(path.relative_to(RULES))):
                self.assertLessEqual(
                    count,
                    MAX_UNICODE_WORD_CLASSES,
                    r"use [0-9A-Za-z_\x{80}-\x{10FFFF}] instead of \w in repeated patterns",
                )

    def test_wide_classes_turn_case_folding_off(self):
        for path in sorted(RULES.rglob("*.rqlp")):
            for pattern in patterns(path.read_text()):
                with self.subTest(rule=str(path.relative_to(RULES)), pattern=pattern[:80]):
                    self.assertEqual(
                        case_folded_wide_classes(pattern),
                        0,
                        r"write (?-i:[...\x{80}-\x{10FFFF}]) in a pattern that uses (?i)",
                    )

    def test_detection(self):
        self.assertEqual(unicode_word_classes(r"\w\\w[^\w]\W"), 3)
        wide = r"[a_\x{80}-\x{10FFFF}]"
        self.assertEqual(case_folded_wide_classes(wide), 0)
        self.assertEqual(case_folded_wide_classes("(?i:x)" + wide), 1)
        self.assertEqual(case_folded_wide_classes("(?i:x(?-i:" + wide + "))"), 0)
        self.assertEqual(case_folded_wide_classes(r"(?i:x)\[(?-i:" + wide + ")"), 0)


if __name__ == "__main__":
    unittest.main()
