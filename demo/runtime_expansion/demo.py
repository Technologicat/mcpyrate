# -*- coding: utf-8; -*-
"""Expand a quoted AST value one layer at a time, or recursively."""

import ast
from copy import deepcopy

from mcpyrate.quotes import macros, q, u  # noqa: F401 -- macro imports
from mcpyrate.metatools import macros, expand1r, expandr  # noqa: F401, F811 -- macro import sentinel
from demo_macros import macros, inc  # noqa: F401, F811 -- macro import sentinel

value = 40
tree = q[inc[inc[u[value]]]]
original = ast.unparse(tree)
print(f"Quoted: {original}")

# Expansion mutates trees. Copy the input so the two cases are independent.
once = expand1r[deepcopy(tree)]
print(f"One layer: {ast.unparse(once)}")
assert sum(isinstance(node, ast.Subscript) for node in ast.walk(once)) == 1

expanded = expandr[deepcopy(tree)]
print(f"Recursive: {ast.unparse(expanded)}")
assert not any(isinstance(node, ast.Subscript) for node in ast.walk(expanded))
assert ast.unparse(tree) == original

# Macro expansion produces syntax; evaluating that syntax is a separate step.
expression = ast.fix_missing_locations(ast.Expression(body=expanded))
result = eval(compile(expression, filename=__file__, mode="eval"))
assert result == 42
print(f"Result: {result}")
