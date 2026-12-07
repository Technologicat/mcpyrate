# -*- coding: utf-8; -*-
"""Trace nested macro invocations; see doc/debugging.md."""

from mcpyrate.debug import macros, step_expansion  # noqa: F401 -- macro imports
from demo_macros import macros, twice  # noqa: F401, F811 -- macro import sentinel

result = step_expansion[twice[twice[21]]]
assert result == 84
print(f"Expression result: {result}")

with step_expansion["detailed"]:
    block_result = twice[twice[21]]
assert block_result == 84
print(f"Block result: {block_result}")
