from __future__ import annotations
from ..state import PipelineState, VideoIntent
from ..llm_client import structured_call
from ..models import MODEL_ROUTING

SYSTEM = (
    "You convert a free-text video creative brief into a structured VideoIntent. "
    "Be decisive - pick the single best-fitting value for every field, don't hedge."
)


def intent_parser_node(state: PipelineState) -> PipelineState:
    cfg = MODEL_ROUTING["intent_parser"]
    intent = structured_call(
        model=cfg.model,
        max_tokens=cfg.max_tokens,
        system=SYSTEM,
        user_content=f"User prompt: {state['user_prompt']!r}\n\nExtract the VideoIntent.",
        output_model=VideoIntent,
    )
    return {**state, "video_intent": intent}
