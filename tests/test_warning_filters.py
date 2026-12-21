"""Matchmaker must not change the warning filters of the process it runs in.

It parses regexes with the standard library's ``sre_parse`` and
``sre_constants``, which are deprecated and warn on import. That warning is
silenced for those two imports only, rather than for the whole process.
"""

import subprocess
import sys
import unittest


SCRIPT = """
import warnings

before = list(warnings.filters)

from matchmaker import generate_negative_samples, generate_positive_samples
from matchmaker.compact import CompactRegexGraphBuilder, LookaroundCompactGraphSampler

pattern = r"(?:[a-z]{2}|\\d)+x?"
builder = CompactRegexGraphBuilder(pattern)
assert LookaroundCompactGraphSampler(builder, validate=True).generate_samples(n=5, seed=0)
assert generate_positive_samples(pattern, n=5, seed=0)
assert generate_negative_samples(pattern, n=5, seed=0, timeout_seconds=0)

assert warnings.filters == before, "warning filters were modified"
"""


class WarningFilterTests(unittest.TestCase):
    def test_import_and_sampling_leave_warning_filters_alone(self):
        # ``-W error`` turns any warning raised along the way into a failure.
        result = subprocess.run(
            [sys.executable, "-W", "error", "-c", SCRIPT],
            capture_output=True,
            text=True,
        )

        self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main()
