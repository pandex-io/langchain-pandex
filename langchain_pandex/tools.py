"""LangChain tools for Pandex: official law and case law from 25 countries and the EU."""

from __future__ import annotations

from typing import Any, Dict, Literal, Optional, Type

from langchain_core.callbacks import AsyncCallbackManagerForToolRun, CallbackManagerForToolRun
from langchain_core.tools import BaseTool
from langchain_core.utils import secret_from_env
from pandex import AsyncPandex, Pandex
from pydantic import BaseModel, ConfigDict, Field, PrivateAttr, SecretStr

__all__ = ["PandexSearch", "PandexDocument", "PandexCitations"]


class _PandexTool(BaseTool):
    """Shared set-up: the key, the base URL and the two clients."""

    model_config = ConfigDict(arbitrary_types_allowed=True)

    api_key: Optional[SecretStr] = Field(default_factory=secret_from_env("PANDEX_API_KEY", default=None))
    """Pandex API key. Read from PANDEX_API_KEY when not given. Free key: https://www.pandex.io/key"""

    base_url: str = "https://api.pandex.io"

    _client: Optional[Pandex] = PrivateAttr(default=None)
    _aclient: Optional[AsyncPandex] = PrivateAttr(default=None)

    def _key(self) -> str:
        # An empty key means: call without one (50 calls a day per address).
        return self.api_key.get_secret_value() if self.api_key else ""

    @property
    def client(self) -> Pandex:
        if self._client is None:
            self._client = Pandex(self._key(), base_url=self.base_url)
        return self._client

    @property
    def async_client(self) -> AsyncPandex:
        if self._aclient is None:
            self._aclient = AsyncPandex(self._key(), base_url=self.base_url)
        return self._aclient

    def _args(self, kw: Dict[str, Any]) -> Dict[str, Any]:
        return {k: v for k, v in kw.items() if v is not None and k != "run_manager"}


class PandexSearchInput(BaseModel):
    query: str = Field(
        description='Words, a question, or a citation ("art. 6:162 BW", "§ 823 BGB", an ECLI, a CELEX number). '
        "Write it in the language of the documents."
    )
    jurisdiction: Optional[str] = Field(
        default=None,
        description='Country codes, comma-separated: "eu", "de", "fr", "nl", "at", "ch", "gb", "us"... '
        "Set it when you know it.",
    )
    kind: Optional[Literal["legislation", "decision", "treaty"]] = Field(
        default=None, description="Only laws, only court decisions, or only treaties."
    )
    court: Optional[str] = Field(default=None, description='Words from the court\'s name, e.g. "Hoge Raad".')
    date_from: Optional[str] = Field(default=None, description="Earliest document date, YYYY-MM-DD.")
    date_to: Optional[str] = Field(default=None, description="Latest document date, YYYY-MM-DD.")
    at: Optional[str] = Field(
        default=None, description="Show laws in their wording in force on this day, YYYY-MM-DD. Default: today."
    )
    limit: Optional[int] = Field(default=None, description="Passages to return, 1-20. Default 5.")


class PandexSearch(_PandexTool):
    """Search official legislation and court decisions with Pandex.

    Setup:
        ``pip install langchain-pandex`` and set ``PANDEX_API_KEY``
        (free key: https://www.pandex.io/key).

    Instantiate:
        .. code-block:: python

            from langchain_pandex import PandexSearch

            tool = PandexSearch()

    Invoke:
        .. code-block:: python

            tool.invoke({"query": "right to erasure personal data", "jurisdiction": "eu", "limit": 3})
    """

    name: str = "pandex_search"
    description: str = (
        "Search official legislation and court decisions from 25 countries and the EU. "
        "Returns passages (an article of a law, a paragraph of a judgment) in their official wording, "
        "each with its document id, element id, date and source url. Pass an id and element to "
        "pandex_document to read more."
    )
    args_schema: Type[BaseModel] = PandexSearchInput

    def _run(
        self,
        query: str,
        run_manager: Optional[CallbackManagerForToolRun] = None,
        **kw: Any,
    ) -> str:
        return self.client.search(query, text=True, **self._args(kw))

    async def _arun(
        self,
        query: str,
        run_manager: Optional[AsyncCallbackManagerForToolRun] = None,
        **kw: Any,
    ) -> str:
        return await self.async_client.search(query, text=True, **self._args(kw))


class PandexDocumentInput(BaseModel):
    id: str = Field(
        description='A document id from a search result, or an identifier or citation: an ECLI, a CELEX '
        'number, "BGB", "art. 6:162 BW".'
    )
    element: Optional[str] = Field(
        default=None,
        description='The part to read: an element id (art_17, chp_2) or its number as written ("823", "6:162", '
        '"Annex III"). Leave out to read from the start.',
    )
    at: Optional[str] = Field(default=None, description="Read the text in force on this day, YYYY-MM-DD.")
    history: Optional[bool] = Field(
        default=None, description="With element: also list the periods of every version of it."
    )
    continue_from: Optional[str] = Field(
        default=None, description="Continue reading from this element id, as given by a previous answer."
    )
    max_tokens: Optional[int] = Field(default=None, description="Size of the answer, 200-8000 tokens. Default 1500.")


class PandexDocument(_PandexTool):
    """Read a law, one article of it, or a court decision with Pandex.

    One article of a law comes with its leading decisions. ``at`` reads the
    wording in force on a past day.

    Instantiate:
        .. code-block:: python

            from langchain_pandex import PandexDocument

            tool = PandexDocument()

    Invoke:
        .. code-block:: python

            tool.invoke({"id": "BGB", "element": "823"})
    """

    name: str = "pandex_document"
    description: str = (
        "Read a law, one article of it, or a court decision in its official wording, optionally as it stood "
        "on a past date. One article of a law comes with the leading decisions on it. Long documents come "
        "in pieces; the answer says how to continue."
    )
    args_schema: Type[BaseModel] = PandexDocumentInput

    def _run(
        self,
        id: str,
        run_manager: Optional[CallbackManagerForToolRun] = None,
        continue_from: Optional[str] = None,
        **kw: Any,
    ) -> str:
        return self.client.document(id, text=True, from_=continue_from, **self._args(kw))

    async def _arun(
        self,
        id: str,
        run_manager: Optional[AsyncCallbackManagerForToolRun] = None,
        continue_from: Optional[str] = None,
        **kw: Any,
    ) -> str:
        return await self.async_client.document(id, text=True, from_=continue_from, **self._args(kw))


class PandexCitationsInput(BaseModel):
    id: str = Field(description="A document id from a result, or an identifier or citation.")
    element: Optional[str] = Field(default=None, description="Only citations of, or from, this article (art_17).")
    direction: Optional[Literal["in", "out"]] = Field(
        default=None, description="in (default): the documents that cite it, leading ones first. out: what it cites."
    )
    order: Optional[Literal["leading", "newest"]] = Field(
        default=None, description="For direction in: leading (default) or newest first."
    )
    limit: Optional[int] = Field(default=None, description="Lines to return, 1-60. Default 15.")


class PandexCitations(_PandexTool):
    """Find what cites a law, an article or a decision (or what it cites) with Pandex.

    Instantiate:
        .. code-block:: python

            from langchain_pandex import PandexCitations

            tool = PandexCitations()

    Invoke:
        .. code-block:: python

            tool.invoke({"id": "32016R0679", "element": "art_17", "limit": 5})
    """

    name: str = "pandex_citations"
    description: str = (
        "List the court decisions and laws that cite a document or one of its articles, the leading ones "
        "first, each with the passage that cites it; or, with direction out, what a document cites."
    )
    args_schema: Type[BaseModel] = PandexCitationsInput

    def _run(
        self,
        id: str,
        run_manager: Optional[CallbackManagerForToolRun] = None,
        **kw: Any,
    ) -> str:
        return self.client.citations(id, text=True, **self._args(kw))

    async def _arun(
        self,
        id: str,
        run_manager: Optional[AsyncCallbackManagerForToolRun] = None,
        **kw: Any,
    ) -> str:
        return await self.async_client.citations(id, text=True, **self._args(kw))
