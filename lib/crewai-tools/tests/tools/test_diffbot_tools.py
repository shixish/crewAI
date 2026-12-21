"""Diffbot tools, run against a fake ``diffbot`` SDK (no network, no real token)."""

import json
import os
import sys
import types
from unittest.mock import AsyncMock, MagicMock, patch

import crewai_tools
from crewai_tools import (
    DiffbotExtractTool,
    DiffbotKnowledgeGraphTool,
    DiffbotSearchTool,
)
from crewai_tools.generate_tool_specs import ToolSpecExtractor
import pytest


ALL_TOOLS = [DiffbotExtractTool, DiffbotSearchTool, DiffbotKnowledgeGraphTool]
DQL = 'type:Organization name:"Diffbot"'


@pytest.fixture
def fake_diffbot(monkeypatch: pytest.MonkeyPatch) -> types.ModuleType:
    module = types.ModuleType("diffbot")
    module.DiffbotError = type("DiffbotError", (Exception,), {})  # type: ignore[attr-defined]
    module.Diffbot = MagicMock(name="Diffbot")  # type: ignore[attr-defined]
    module.DiffbotAsync = MagicMock(name="DiffbotAsync")  # type: ignore[attr-defined]
    module.resolve_token = lambda token=None: (  # type: ignore[attr-defined]
        token or os.environ.get("DIFFBOT_API_TOKEN", "")
    ).strip()
    monkeypatch.setitem(sys.modules, "diffbot", module)
    monkeypatch.delenv("DIFFBOT_API_TOKEN", raising=False)
    monkeypatch.delenv("DIFFBOT_TOKEN", raising=False)
    return module


def test_extract_passes_arguments(fake_diffbot: types.ModuleType) -> None:
    data = {"objects": [{"title": "T"}]}
    fake_diffbot.Diffbot.return_value.extract.return_value = data

    tool = DiffbotExtractTool(api_token="test-token")
    result = tool.run(url="https://example.com", api="article")

    assert json.loads(result) == data
    fake_diffbot.Diffbot.assert_called_once_with(token="test-token")
    fake_diffbot.Diffbot.return_value.extract.assert_called_once_with(
        "https://example.com", api="article", fmt="markdown"
    )


def test_extract_json_format_and_default_api(fake_diffbot: types.ModuleType) -> None:
    client = fake_diffbot.Diffbot.return_value
    client.extract.return_value = {}

    DiffbotExtractTool(api_token="test-token", fmt="json").run(url="https://a.com")

    client.extract.assert_called_once_with("https://a.com", api="analyze", fmt="json")


def test_search_defaults_and_custom(fake_diffbot: types.ModuleType) -> None:
    client = fake_diffbot.Diffbot.return_value
    client.web_search.return_value = {"search_results": [{"title": "x"}]}

    result = DiffbotSearchTool(api_token="test-token").run(query="q")
    assert "search_results" in json.loads(result)
    client.web_search.assert_called_with("q", num_results=5, snippet_length=None)

    DiffbotSearchTool(
        api_token="test-token", num_results=3, snippet_length="short"
    ).run(query="q")
    client.web_search.assert_called_with("q", num_results=3, snippet_length="short")


def test_knowledge_graph_defaults_and_custom(fake_diffbot: types.ModuleType) -> None:
    client = fake_diffbot.Diffbot.return_value
    client.dql.return_value = {"data": []}

    result = DiffbotKnowledgeGraphTool(api_token="test-token").run(query=DQL)
    assert json.loads(result) == {"data": []}
    client.dql.assert_called_with(DQL, size=5, filter=None)

    DiffbotKnowledgeGraphTool(api_token="test-token", size=2, filter="name").run(
        query=DQL
    )
    client.dql.assert_called_with(DQL, size=2, filter="name")


def test_token_from_env(
    fake_diffbot: types.ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("DIFFBOT_API_TOKEN", "env-token")
    DiffbotSearchTool()
    fake_diffbot.Diffbot.assert_called_once_with(token="env-token")


def test_token_fallback_to_diffbot_token(
    fake_diffbot: types.ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("DIFFBOT_TOKEN", "mcp-token")
    DiffbotSearchTool()
    fake_diffbot.Diffbot.assert_called_once_with(token="mcp-token")


def test_explicit_token_wins_over_env(
    fake_diffbot: types.ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("DIFFBOT_API_TOKEN", "env-token")
    DiffbotSearchTool(api_token="explicit-token")
    fake_diffbot.Diffbot.assert_called_once_with(token="explicit-token")


@pytest.mark.parametrize("tool_cls", ALL_TOOLS)
def test_missing_token_raises(
    fake_diffbot: types.ModuleType, tool_cls: type
) -> None:
    with pytest.raises(ValueError, match="DIFFBOT_API_TOKEN"):
        tool_cls()


@pytest.mark.parametrize(
    ("tool_cls", "method", "kwargs"),
    [
        (DiffbotExtractTool, "extract", {"url": "https://a.com"}),
        (DiffbotSearchTool, "web_search", {"query": "q"}),
        (DiffbotKnowledgeGraphTool, "dql", {"query": DQL}),
    ],
)
def test_api_error_is_returned_as_text(
    fake_diffbot: types.ModuleType, tool_cls: type, method: str, kwargs: dict
) -> None:
    error = fake_diffbot.DiffbotError("Diffbot API error 401: bad token")
    getattr(fake_diffbot.Diffbot.return_value, method).side_effect = error

    result = tool_cls(api_token="test-token").run(**kwargs)

    assert isinstance(result, str)
    assert "Diffbot" in result
    assert "401" in result


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("tool_cls", "method", "kwargs", "expected_args", "expected_kwargs"),
    [
        (
            DiffbotExtractTool,
            "extract",
            {"url": "https://a.com"},
            ("https://a.com",),
            {"api": "analyze", "fmt": "markdown"},
        ),
        (
            DiffbotSearchTool,
            "web_search",
            {"query": "q"},
            ("q",),
            {"num_results": 5, "snippet_length": None},
        ),
        (
            DiffbotKnowledgeGraphTool,
            "dql",
            {"query": DQL},
            (DQL,),
            {"size": 5, "filter": None},
        ),
    ],
)
async def test_async_run(
    fake_diffbot: types.ModuleType,
    tool_cls: type,
    method: str,
    kwargs: dict,
    expected_args: tuple,
    expected_kwargs: dict,
) -> None:
    mock = AsyncMock(return_value={"ok": True})
    setattr(fake_diffbot.DiffbotAsync.return_value, method, mock)

    result = await tool_cls(api_token="test-token").arun(**kwargs)

    assert json.loads(result) == {"ok": True}
    mock.assert_awaited_once_with(*expected_args, **expected_kwargs)


def test_missing_sdk_error_names_the_extra(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(sys.modules, "diffbot", None)

    with patch("click.confirm", return_value=False):
        with pytest.raises(ImportError, match=r"crewai-tools\[diffbot\]"):
            DiffbotSearchTool(api_token="test-token")


@pytest.mark.parametrize(
    ("tool_cls", "required"),
    [
        (DiffbotExtractTool, ["url"]),
        (DiffbotSearchTool, ["query"]),
        (DiffbotKnowledgeGraphTool, ["query"]),
    ],
)
def test_exported_and_described_for_tool_specs(
    tool_cls: type, required: list[str]
) -> None:
    assert getattr(crewai_tools.tools, tool_cls.__name__) is tool_cls
    assert tool_cls.__name__ in crewai_tools.__all__
    assert tool_cls.__name__ in crewai_tools.tools.__all__

    extractor = ToolSpecExtractor()
    extractor.extract_tool_info(tool_cls)
    (spec,) = extractor.tools_spec

    assert spec["package_dependencies"] == ["diffbot"]
    env = {e["name"]: e["required"] for e in spec["env_vars"]}
    assert env["DIFFBOT_API_TOKEN"] is True
    assert "DIFFBOT_TOKEN" not in env
    assert spec["run_params_schema"]["required"] == required
