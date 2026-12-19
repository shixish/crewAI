from pydantic import BaseModel, Field

from crewai_tools.tools.diffbot_tools.diffbot_base_tool import DiffbotBaseTool


class DiffbotKnowledgeGraphToolSchema(BaseModel):
    """Input schema for DiffbotKnowledgeGraphTool."""

    query: str = Field(
        ...,
        description=(
            "A Diffbot Query Language (DQL) query, e.g. "
            'type:Organization name:"Diffbot" or '
            'type:Person employments.employer.name:"Diffbot".'
        ),
    )


class DiffbotKnowledgeGraphTool(DiffbotBaseTool):
    """Query the Diffbot Knowledge Graph with Diffbot Query Language (DQL).

    Attributes:
        name: The name of the tool.
        description: A description of the tool's purpose.
        args_schema: The schema for the tool's arguments.
        size: Maximum number of entities to return.
        filter: Space-separated entity fields to return (DQL filter).
        api_token: Diffbot API token (see DiffbotBaseTool).
    """

    name: str = "Diffbot Knowledge Graph"
    description: str = (
        "Query the Diffbot Knowledge Graph with Diffbot Query Language (DQL) to "
        "find organizations, people, articles, products and other entities. "
        "Returns JSON."
    )
    args_schema: type[BaseModel] = DiffbotKnowledgeGraphToolSchema
    size: int = Field(default=5, description="Maximum number of entities to return.")
    filter: str | None = Field(
        default=None,
        description=(
            "Space-separated entity fields to return (DQL filter), e.g. "
            "'name homepageUri description'. Keeps responses small."
        ),
    )

    def _run(self, query: str) -> str:
        return self._execute("dql", query, size=self.size, filter=self.filter)

    async def _arun(self, query: str) -> str:
        return await self._aexecute("dql", query, size=self.size, filter=self.filter)
