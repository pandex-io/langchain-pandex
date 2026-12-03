"""Calls the live API. Runs only with PANDEX_API_KEY set."""

import os
from typing import Any

import pytest
from langchain_core.tools import BaseTool
from langchain_tests.integration_tests import ToolsIntegrationTests

from langchain_pandex import PandexCitations, PandexDocument, PandexSearch

pytestmark = pytest.mark.skipif(not os.environ.get("PANDEX_API_KEY"), reason="needs PANDEX_API_KEY")


class TestPandexSearchIntegration(ToolsIntegrationTests):
    @property
    def tool_constructor(self) -> type[BaseTool]:
        return PandexSearch

    @property
    def tool_invoke_params_example(self) -> dict[str, Any]:
        return {"query": "right to erasure personal data", "jurisdiction": "eu", "limit": 2}


class TestPandexDocumentIntegration(ToolsIntegrationTests):
    @property
    def tool_constructor(self) -> type[BaseTool]:
        return PandexDocument

    @property
    def tool_invoke_params_example(self) -> dict[str, Any]:
        return {"id": "Code civil", "element": "1382", "at": "2015-01-01"}


class TestPandexCitationsIntegration(ToolsIntegrationTests):
    @property
    def tool_constructor(self) -> type[BaseTool]:
        return PandexCitations

    @property
    def tool_invoke_params_example(self) -> dict[str, Any]:
        return {"id": "32016R0679", "element": "art_17", "limit": 3}


def test_answers_hold_the_law():
    assert "32016R0679" in PandexSearch().invoke({"query": "right to erasure personal data", "jurisdiction": "eu"})
    assert "Tout fait quelconque" in PandexDocument().invoke({"id": "Code civil", "element": "1382", "at": "2015-01-01"})
    assert "62020CJ0175" in PandexCitations().invoke({"id": "32016R0679", "element": "art_17", "limit": 5})
