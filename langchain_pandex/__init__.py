"""LangChain tools for Pandex: official law and case law from 25 countries and the EU."""

from importlib.metadata import PackageNotFoundError, version

from langchain_pandex.tools import PandexCitations, PandexDocument, PandexSearch

try:
    __version__ = version(__package__)
except PackageNotFoundError:
    __version__ = ""

__all__ = ["PandexSearch", "PandexDocument", "PandexCitations", "__version__"]
