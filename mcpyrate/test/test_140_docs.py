# -*- coding: utf-8 -*-
"""The documentation's links and tables of contents resolve.

Checked by `spiritlevel` over every tracked Markdown file, with its settings in `[tool.spiritlevel.links]`
in `pyproject.toml`. The documents are the ones git tracks, so outside a git work tree this is skipped.
"""

import os

from spiritlevel.links import NotInGitWorkTree, check_project

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def runtests():
    def test_docs_links_and_tables_of_contents_resolve():
        try:
            results, n_checked = check_project(ROOT)
        except NotInGitWorkTree:
            print("    skipped test_docs_links_and_tables_of_contents_resolve (not in a git work tree)")
            return
        assert n_checked > 0, "no tracked Markdown found, so this test checked nothing"
        assert results == {}, results
    test_docs_links_and_tables_of_contents_resolve()
