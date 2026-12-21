from typing import Literal

from pydantic import BaseModel, Field

from crewai_tools.tools.diffbot_tools.diffbot_base_tool import DiffbotBaseTool


class DiffbotSearchToolSchema(BaseModel):
    """Input schema for DiffbotSearchTool."""

    query: str = Field(..., description="The web search query.")


class DiffbotSearchTool(DiffbotBaseTool):
    """Search the web with the Diffbot web search API.

    Attributes:
        name: The name of the tool.
        description: A description of the tool's purpose.
        args_schema: The schema for the tool's arguments.
        num_results: Maximum number of results to return.
        snippet_length: How much matching page content to return per result.
        api_token: Diffbot API token (see DiffbotBaseTool).
    """

    name: str = "Diffbot Web Search"
    description: str = (
        "Search the web with the Diffbot web search API. Returns JSON with "
        "ranked results (title, pageUrl, content snippet, date)."
    )
    args_schema: type[BaseModel] = DiffbotSearchToolSchema
    num_results: int | None = Field(
        default=5,
        description="Maximum number of results to return. None uses the API default.",
    )
    snippet_length: Literal["short", "medium", "long", "full"] | None = Field(
        default=None,
        description=(
            "How much matching page content to return per result. "
            "None uses the API default."
        ),
    )

    def _run(self, query: str) -> str:
        return self._execute(
            "web_search",
            query,
            num_results=self.num_results,
            snippet_length=self.snippet_length,
        )

    async def _arun(self, query: str) -> str:
        return await self._aexecute(
            "web_search",
            query,
            num_results=self.num_results,
            snippet_length=self.snippet_length,
        )
