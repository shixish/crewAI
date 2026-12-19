from typing import Literal

from pydantic import BaseModel, Field

from crewai_tools.tools.diffbot_tools.diffbot_base_tool import DiffbotBaseTool


class DiffbotExtractToolSchema(BaseModel):
    """Input schema for DiffbotExtractTool."""

    url: str = Field(
        ..., description="The URL of the web page to extract content from."
    )
    api: Literal[
        "analyze",
        "article",
        "product",
        "discussion",
        "job",
        "image",
        "video",
        "list",
        "event",
    ] = Field(
        default="analyze",
        description=(
            "Diffbot Extract API to use. 'analyze' auto-detects the page type; "
            "pick a specific type (e.g. 'article', 'product') when known."
        ),
    )


class DiffbotExtractTool(DiffbotBaseTool):
    """Extract structured content from a URL with the Diffbot Extract API.

    Attributes:
        name: The name of the tool.
        description: A description of the tool's purpose.
        args_schema: The schema for the tool's arguments.
        fmt: Output format, 'markdown' (LLM-friendly text) or 'json' (full
            structured fields).
        api_token: Diffbot API token (see DiffbotBaseTool).
    """

    name: str = "Diffbot Extract"
    description: str = (
        "Extract clean, structured content (title, text, author, date, images "
        "and more) from any web page URL using the Diffbot Extract API. "
        "Returns JSON."
    )
    args_schema: type[BaseModel] = DiffbotExtractToolSchema
    fmt: Literal["markdown", "json"] = Field(
        default="markdown",
        description=(
            "'markdown' returns LLM-friendly page text; "
            "'json' returns Diffbot's full structured fields."
        ),
    )

    def _run(self, url: str, api: str = "analyze") -> str:
        return self._execute("extract", url, api=api, fmt=self.fmt)

    async def _arun(self, url: str, api: str = "analyze") -> str:
        return await self._aexecute("extract", url, api=api, fmt=self.fmt)
