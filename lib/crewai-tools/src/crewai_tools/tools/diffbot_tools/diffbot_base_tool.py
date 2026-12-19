from __future__ import annotations

import json
import os
from typing import Any

from crewai.tools import BaseTool, EnvVar
from pydantic import ConfigDict, Field, PrivateAttr


class DiffbotBaseTool(BaseTool):
    """Shared setup for Diffbot tools: token resolution, SDK clients and errors.

    The token is resolved from ``api_token``, then ``DIFFBOT_API_TOKEN`` /
    ``~/.diffbot/credentials`` (via ``diffbot.resolve_token``), then
    ``DIFFBOT_TOKEN`` (the variable the Diffbot MCP server uses).

    Attributes:
        api_token: Diffbot API token. Get a free one at
            https://app.diffbot.com/get-started.
    """

    model_config = ConfigDict(arbitrary_types_allowed=True)

    api_token: str | None = Field(
        default=None,
        description=(
            "Diffbot API token. Falls back to DIFFBOT_API_TOKEN, "
            "~/.diffbot/credentials, then DIFFBOT_TOKEN. "
            "Get a free token at https://app.diffbot.com/get-started."
        ),
        json_schema_extra={"required": False},
    )
    package_dependencies: list[str] = Field(default_factory=lambda: ["diffbot"])
    env_vars: list[EnvVar] = Field(
        default_factory=lambda: [
            EnvVar(
                name="DIFFBOT_API_TOKEN",
                description=(
                    "API token for Diffbot "
                    "(free token at https://app.diffbot.com/get-started)"
                ),
                required=True,
            ),
            EnvVar(
                name="DIFFBOT_TOKEN",
                description=(
                    "Fallback Diffbot API token variable, "
                    "as used by the Diffbot MCP server"
                ),
                required=False,
            ),
        ]
    )
    _client: Any = PrivateAttr(default=None)
    _async_client: Any = PrivateAttr(default=None)

    def __init__(self, **kwargs: Any) -> None:
        super().__init__(**kwargs)
        try:
            from diffbot import Diffbot, DiffbotAsync, resolve_token
        except ImportError:
            import click

            if click.confirm(
                "You are missing the 'diffbot' package. Would you like to install it?"
            ):
                import subprocess

                subprocess.run(["uv", "add", "diffbot"], check=True)  # noqa: S607
                from diffbot import Diffbot, DiffbotAsync, resolve_token
            else:
                raise ImportError(
                    f"The 'diffbot' package is required to use {type(self).__name__}. "
                    "Please install it with: uv add 'crewai-tools[diffbot]'"
                ) from None

        token = resolve_token(self.api_token) or os.getenv("DIFFBOT_TOKEN", "").strip()
        if not token:
            raise ValueError(
                f"{type(self).__name__} requires a Diffbot API token. Set the "
                "DIFFBOT_API_TOKEN environment variable or pass api_token=... "
                "Get a free token at https://app.diffbot.com/get-started."
            )
        self._client = Diffbot(token=token)
        self._async_client = DiffbotAsync(token=token)

    def _execute(self, method: str, *args: Any, **kwargs: Any) -> str:
        """Call a sync SDK method and return its result as JSON, or an error."""
        from diffbot import DiffbotError

        try:
            result = getattr(self._client, method)(*args, **kwargs)
        except DiffbotError as e:
            return f"Diffbot {method} request failed: {e}"
        return json.dumps(result, indent=2, default=str)

    async def _aexecute(self, method: str, *args: Any, **kwargs: Any) -> str:
        """Async twin of :meth:`_execute`."""
        from diffbot import DiffbotError

        try:
            result = await getattr(self._async_client, method)(*args, **kwargs)
        except DiffbotError as e:
            return f"Diffbot {method} request failed: {e}"
        return json.dumps(result, indent=2, default=str)
