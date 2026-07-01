"""
Thin wrapper that forces every LLM call to return structured (tool-call)
output, so no agent ever parses free-text. Each agent defines a Pydantic
model; this helper turns it into a single-tool "extraction" call and
returns the parsed/validated object.
"""
from __future__ import annotations

import os
from typing import Type, TypeVar
from pydantic import BaseModel
import anthropic

T = TypeVar("T", bound=BaseModel)

_client: anthropic.Anthropic | None = None


def get_client() -> anthropic.Anthropic:
    global _client
    if _client is None:
        _client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
    return _client


def structured_call(
    *,
    model: str,
    max_tokens: int,
    system: str,
    user_content: str,
    output_model: Type[T],
    images: list[dict] | None = None,
) -> T:
    """
    Calls Claude with a single forced tool whose schema is output_model's
    JSON schema. Returns a validated instance of output_model.

    `images` (optional) is a list of {"media_type": ..., "data": base64str}
    dicts appended as image blocks before the text block (used by the
    Image Analyser node for vision input).
    """
    tool_name = f"emit_{output_model.__name__.lower()}"
    schema = output_model.model_json_schema()
    # Anthropic tool schemas don't want a top-level "title"/"description"
    # collision with the tool itself; strip title, keep the rest.
    schema.pop("title", None)

    content_blocks: list[dict] = []
    if images:
        for img in images:
            content_blocks.append(
                {
                    "type": "image",
                    "source": {
                        "type": "base64",
                        "media_type": img["media_type"],
                        "data": img["data"],
                    },
                }
            )
    content_blocks.append({"type": "text", "text": user_content})

    client = get_client()
    response = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        system=system,
        tools=[
            {
                "name": tool_name,
                "description": f"Return the result as a {output_model.__name__} object.",
                "input_schema": schema,
            }
        ],
        tool_choice={"type": "tool", "name": tool_name},
        messages=[{"role": "user", "content": content_blocks}],
    )

    for block in response.content:
        if block.type == "tool_use" and block.name == tool_name:
            return output_model.model_validate(block.input)

    raise RuntimeError(f"Model did not return expected tool call '{tool_name}'")
