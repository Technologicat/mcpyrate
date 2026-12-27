**Navigation**

- [Main user manual](main.md)
- [Quasiquotes and `mcpyrate.metatools`](quasiquotes.md)
- [REPL and `macropython`](repl.md)
- [The `mcpyrate` compiler](compiler.md)
- [AST walkers](walkers.md)
- [Dialects](dialects.md)
- **Step through a macro expansion**
- [Troubleshooting](troubleshooting.md)

# Step through a macro expansion

When a macro produces unexpected code, wrap its invocation in
`mcpyrate.debug.step_expansion` to see the intermediate trees. The trace goes
to **standard error at macro expansion time**; the expanded program still
runs normally afterward.

The complete example is in [`demo/step_expansion/`](../demo/step_expansion/).
From the repository root, after the [development setup](../README.md#development-mode-for-developing-mcpyrate-itself), run:

```bash
pdm run macropython -C demo/step_expansion
pdm run macropython demo/step_expansion/demo.py
```

## Trace an expression

[`demo_macros.py`](../demo/step_expansion/demo_macros.py) defines a macro that
wraps an expression in a multiplication:

```python
from mcpyrate.quotes import macros, q, a

def twice(tree, *, syntax, **kw):
    if syntax != "expr":
        raise SyntaxError("twice is an expression macro only")
    return q[2 * a[tree]]
```

Here `q` builds an AST and `a[tree]` splices the input AST into it. See
[quasiquotes](quasiquotes.md) for the notation. In the separate
[`demo.py`](../demo/step_expansion/demo.py), macro-import both `twice` and
the tracing utility:

```python
from mcpyrate.debug import macros, step_expansion
from demo_macros import macros, twice

result = step_expansion[twice[twice[21]]]
assert result == 84
print(f"Expression result: {result}")
```

The trace is below, with terminal colors omitted and the varying tree ID
and absolute filename replaced by placeholders:

```text
**Tree <id> (<filename>) before macro expansion:
  twice[twice[21]]
**Tree <id> (<filename>) after step 1:
  (2 * twice[21])
**Tree <id> (<filename>) after step 2:
  (2 * (2 * 21))
**Tree <id> (<filename>) macro expansion complete after 2 steps.
```

The first step replaces the outer invocation; its output still contains
`twice[21]`. The second replaces that remaining invocation. No arithmetic
has run yet: these are representations of ASTs. At run time, the expanded
expression evaluates to `84`, and standard output receives
`Expression result: 84`.

This two-step behavior follows from this macro's implementation: it returns
its input inside a new tree without expanding it first. A macro that
explicitly expands its input can do more work within one step; see the
[expansion-stepping troubleshooting notes](troubleshooting.md#expansion-stepping).

## Trace a block in detail

The same demo also uses the block form:

```python
with step_expansion["detailed"]:
    block_result = twice[twice[21]]
assert block_result == 84
print(f"Block result: {block_result}")
```

`"detailed"` adds an `Applying twice at subtree ...` report and its
`Result:` for each invocation, in addition to showing the whole block
after each step. This helps locate which invocation produced an unexpected
subtree when a block contains several macros. The block still runs and
prints `Block result: 84`.

For raw AST nodes and their source location fields, change the expression
form to `step_expansion["dump"][twice[twice[21]]]`, or use
`with step_expansion["dump", "detailed"]:` for a block. The default renderer
shows Python-like debug notation, including otherwise invisible nodes;
it is not a promise of runnable Python source.

## Check which name invokes a macro

If a call such as `twice[21]` survives expansion unchanged, check the
name at the use site. For example, import the demo macro under an alias
and put `show_bindings` on a line of its own. From the repository root,
run this in a shell that supports multiline single quotes.

```bash
python -m mcpyrate.repl.macropython -c 'from mcpyrate.debug import macros, show_bindings
from demo.step_expansion.demo_macros import macros, twice as double
show_bindings
print(double[21])'
```

At expansion time, `show_bindings` prints the local macro bindings to
standard error. The two entries are shown here without terminal colors.

```text
    double: demo.step_expansion.demo_macros.twice
    show_bindings: mcpyrate.debug.show_bindings
```

Read each line from left to right. The name you can use is `double`,
and the function that expands it is `twice` in the demo module.
At run time the program prints `42` to standard output. Try changing
only `double[21]` to `twice[21]`. The binding report stays the same,
but Python now raises `NameError` because this example never bound
the name `twice`.

## Run the trace again

An imported module may load previously expanded bytecode on a later run.
Then its run-time output remains, but its expansion-time trace does not
repeat. Saving the source again makes it eligible for re-expansion. For
other ways to force re-expansion, see
[bytecode caching](troubleshooting.md#i-just-ran-my-program-again-and-no-macro-expansion-is-happening).
The first command above clears only this demo's bytecode caches, so running
both commands again repeats the trace. Merely using a new process or
disabling bytecode writes does not prevent Python from reading an existing
cache.

For an AST value that already exists **at run time**, use
[`mcpyrate.metatools.stepr`](../mcpyrate/metatools.py) instead. Wrapping the
expression that creates that value in `step_expansion` shows expansion of
the creating expression, not later expansion of the value it returns.
