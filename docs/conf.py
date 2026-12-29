"""Configuration file for the Sphinx documentation builder.

For the full list of built-in configuration values, see the documentation:
https://www.sphinx-doc.org/en/master/usage/configuration.html
"""

# -- Project information -----------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#project-information

from enum_tools.documentation import document_enum
from sphinx.application import Sphinx

from gravify import __version__
from gravify.avatars import DefaultImage, Rating

project = 'Gravify'
copyright = '2025 Benjamin Soyka'  # noqa: A001
author = 'Ben Soyka'
release = __version__

# -- General configuration ---------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#general-configuration

extensions = [
    'sphinx.ext.autodoc',
    'sphinx.ext.napoleon',
    'sphinx.ext.viewcode',
    'enum_tools.autoenum',
    'sphinxcontrib.autodoc_pydantic',
]

templates_path = ['_templates']
exclude_patterns = ['_build', 'Thumbs.db', '.DS_Store']

# -- Options for HTML output -------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#options-for-html-output

html_theme = 'alabaster'
html_static_path: list[str] = [
    # '_static'
]


def setup(_app: Sphinx) -> None:
    """Expose enum member docstrings to autoenum during the docs build."""
    document_enum(DefaultImage)
    document_enum(Rating)
