"""An empty negative assertion, ``(?!)`` or ``(?<!)``, can never match.

Python 3.13+ parses it into a FAILURE op, Python 3.11 and 3.12 into an
ASSERT_NOT with an empty body. Both must be treated as a dead branch, which is
also what recursion references such as ``(?R)`` are normalized to.
"""

import sre_parse
import unittest
import warnings

from matchmaker import RegexGraphBuilder, generate_positive_samples
from matchmaker.compact import CompactRegexGraphBuilder, LookaroundCompactGraphSampler
from matchmaker.parser import is_failure_op


warnings.filterwarnings("ignore", category=DeprecationWarning)


EMPTY_NEGATIVE_ASSERTIONS = (r"(?!)", r"(?<!)")


def first_item(pattern):
    return sre_parse.parse(pattern).data[0]


class EmptyNegativeAssertionTests(unittest.TestCase):
    def test_empty_negative_assertion_is_failure_op(self):
        for pattern in EMPTY_NEGATIVE_ASSERTIONS:
            with self.subTest(pattern=pattern):
                self.assertTrue(is_failure_op(*first_item(pattern)))

    def test_other_items_are_not_failure_ops(self):
        for pattern in (r"(?!x)", r"(?<!x)", r"(?=)", r"(?<=)", r"(?=x)", r"a", r"()"):
            with self.subTest(pattern=pattern):
                self.assertFalse(is_failure_op(*first_item(pattern)))

    def test_compact_graph_has_no_paths(self):
        for pattern in EMPTY_NEGATIVE_ASSERTIONS:
            with self.subTest(pattern=pattern):
                builder = CompactRegexGraphBuilder(pattern)

                self.assertEqual([node.kind for node in builder.root.children], ["impossible"])
                self.assertEqual(builder.count_paths(), 0)
                self.assertEqual(builder.generate_samples(n=10, seed=0, validate=True), [])

    def test_flat_graph_has_no_paths(self):
        for pattern in EMPTY_NEGATIVE_ASSERTIONS:
            with self.subTest(pattern=pattern):
                builder = RegexGraphBuilder(pattern)

                self.assertEqual(builder.count_paths()[0], 0)
                self.assertEqual(builder.count_main_space().total, 0)
                self.assertEqual(generate_positive_samples(pattern, n=10, seed=0), [])

    def test_dead_branch_leaves_other_alternatives(self):
        for pattern in (r"a|(?!)", r"a|(?<!)", r"x(?:b|(?<!))y"):
            with self.subTest(pattern=pattern):
                builder = CompactRegexGraphBuilder(pattern)
                samples = LookaroundCompactGraphSampler(builder, validate=True).generate_samples(n=10, seed=0)

                self.assertEqual(builder.count_paths(), 1)
                self.assertEqual(len(samples), 1)
                self.assertEqual(RegexGraphBuilder(pattern).count_main_space().total, 1)

    def test_non_empty_negative_assertion_is_not_a_dead_branch(self):
        for pattern in (r"(?!x)a", r"(?<!x)a"):
            with self.subTest(pattern=pattern):
                builder = CompactRegexGraphBuilder(pattern)
                samples = LookaroundCompactGraphSampler(builder, validate=True).generate_samples(n=10, seed=0)

                self.assertEqual(samples, ["a"])


if __name__ == "__main__":
    unittest.main()
