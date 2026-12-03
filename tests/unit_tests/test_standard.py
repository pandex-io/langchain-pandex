from typing import Any

from langchain_core.tools import BaseTool
from langchain_tests.unit_tests import ToolsUnitTests

from langchain_pandex import PandexCitations, PandexDocument, PandexSearch


class TestPandexSearchUnit(ToolsUnitTests):
    @property
    def tool_constructor(self) -> type[BaseTool]:
        return PandexSearch

    @property
    def tool_constructor_params(self) -> dict[str, Any]:
        return {"api_key": "px_test"}

    @property
    def tool_invoke_params_example(self) -> dict[str, Any]:
        return {"query": "right to erasure", "jurisdiction": "eu", "limit": 3}

    @property
    def init_from_env_params(self) -> tuple[dict[str, str], dict[str, Any], dict[str, Any]]:
        return {"PANDEX_API_KEY": "px_env"}, {}, {"api_key": "px_env"}


class TestPandexDocumentUnit(ToolsUnitTests):
    @property
    def tool_constructor(self) -> type[BaseTool]:
        return PandexDocument

    @property
    def tool_constructor_params(self) -> dict[str, Any]:
        return {"api_key": "px_test"}

    @property
    def tool_invoke_params_example(self) -> dict[str, Any]:
        return {"id": "BGB", "element": "823", "at": "2015-01-01"}


class TestPandexCitationsUnit(ToolsUnitTests):
    @property
    def tool_constructor(self) -> type[BaseTool]:
        return PandexCitations

    @property
    def tool_constructor_params(self) -> dict[str, Any]:
        return {"api_key": "px_test"}

    @property
    def tool_invoke_params_example(self) -> dict[str, Any]:
        return {"id": "32016R0679", "element": "art_17", "limit": 3}
