# -*- coding: utf-8; -*-
"""A small expression macro for the expansion-stepping tutorial."""

from mcpyrate.quotes import macros, q, a  # noqa: F401 -- macro imports

def twice(tree, *, syntax, **kw):
    """[syntax, expr] Multiply the value of an expression by two."""
    if syntax != "expr":
        raise SyntaxError("twice is an expression macro only")
    return q[2 * a[tree]]
