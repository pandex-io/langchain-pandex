import json

import httpx
from pandex import AsyncPandex, Pandex

from langchain_pandex import PandexCitations, PandexDocument, PandexSearch


def _mock(seen):
    def handle(request):
        seen.append(request)
        return httpx.Response(200, text="answer")

    return httpx.MockTransport(handle)


def _wire(tool, seen):
    tool._client = Pandex("k", http_client=httpx.Client(transport=_mock(seen)))
    tool._aclient = AsyncPandex("k", http_client=httpx.AsyncClient(transport=_mock(seen)))
    return tool


def test_search_body():
    seen = []
    tool = _wire(PandexSearch(api_key="k"), seen)
    assert tool.invoke({"query": "erasure", "jurisdiction": "eu", "limit": 3}) == "answer"
    assert seen[-1].url.path == "/v1/search" and seen[-1].url.params["format"] == "text"
    assert json.loads(seen[-1].content) == {"query": "erasure", "jurisdiction": "eu", "limit": 3}


def test_document_continue_from():
    seen = []
    tool = _wire(PandexDocument(api_key="k"), seen)
    tool.invoke({"id": "BGB", "element": "823", "at": "2015-01-01", "continue_from": "art_824"})
    assert json.loads(seen[-1].content) == {"id": "BGB", "element": "823", "at": "2015-01-01", "from": "art_824"}


async def test_citations_async():
    seen = []
    tool = _wire(PandexCitations(api_key="k"), seen)
    assert await tool.ainvoke({"id": "32016R0679", "element": "art_17"}) == "answer"
    assert json.loads(seen[-1].content) == {"id": "32016R0679", "element": "art_17"}
