# -*- coding: utf-8; -*-
"""An expression macro for the run-time expansion example."""

__all__ = ["inc"]

from mcpyrate.quotes import macros, q, a  # noqa: F401 -- macro imports

def inc(tree, *, syntax, **kw):
    """[syntax, expr] Add one to the value of an expression."""
    if syntax != "expr":
        raise SyntaxError("inc is an expression macro only")
    return q[a[tree] + 1]
