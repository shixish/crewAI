# Diffbot Tools

## Description
These tools let CrewAI agents use [Diffbot](https://www.diffbot.com/) through the official [`diffbot`](https://pypi.org/project/diffbot/) Python SDK:

- `DiffbotExtractTool`: extract structured content from a URL.
- `DiffbotSearchTool`: search the web with Diffbot web search.
- `DiffbotKnowledgeGraphTool`: query the Diffbot Knowledge Graph with Diffbot Query Language (DQL).

> The old `diffbot-python` package is legacy and no longer updated. Use `diffbot`.

## Installation
```shell
uv add crewai[tools] diffbot
```

Get a free Diffbot token at https://app.diffbot.com/get-started and set it as `DIFFBOT_API_TOKEN` (`DIFFBOT_TOKEN` and `~/.diffbot/credentials` are also read).

## Example

```python
from crewai_tools import (
    DiffbotExtractTool,
    DiffbotKnowledgeGraphTool,
    DiffbotSearchTool,
)

extract = DiffbotExtractTool(api_token="YOUR_DIFFBOT_TOKEN")
print(extract.run(url="https://example.com", api="article"))

search = DiffbotSearchTool(num_results=3)
print(search.run(query="latest CrewAI news"))

kg = DiffbotKnowledgeGraphTool(size=3, filter="name homepageUri")
print(kg.run(query='type:Organization name:"Diffbot"'))
```

## Arguments

All tools accept `api_token` (optional, defaults to the environment).

- `DiffbotExtractTool`: `fmt` (`"markdown"` or `"json"`); run args `url`, `api` (default `"analyze"`).
- `DiffbotSearchTool`: `num_results` (default 5), `snippet_length`; run arg `query`.
- `DiffbotKnowledgeGraphTool`: `size` (default 5), `filter`; run arg `query` (DQL).
