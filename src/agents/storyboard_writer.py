from __future__ import annotations
from ..state import PipelineState, Storyboard
from ..llm_client import structured_call
from ..models import MODEL_ROUTING
from ..rag.vector_store import get_store

SYSTEM = (
    "You are a storyboard writer for short event highlight reels. Given the "
    "video intent, the per-image analysis, and retrieved style guidance, select "
    "the best subset of images (not all need be used - skip low-quality or "
    "redundant ones) and sequence them into a narrative arc: opener -> build -> "
    "climax -> closer. Assign timing, captions (respecting caption_tone), "
    "transition_in (respecting transition_preference), and camera_motion. "
    "Follow the retrieved style guidance closely for pacing and density."
)


def storyboard_writer_node(state: PipelineState) -> PipelineState:
    intent = state["video_intent"]
    analysis = state["image_analysis"]
    cfg = MODEL_ROUTING["storyboard_writer"]

    store = get_store()
    style_query = f"{intent.visual_style} {intent.caption_tone} {intent.pacing}"
    style_context = store.query_style(style_query, n_results=3)
    style_block = "\n---\n".join(style_context)

    user_content = (
        f"Video intent: {intent.model_dump_json()}\n\n"
        f"Retrieved style guidance:\n{style_block}\n\n"
        f"Image analysis: {analysis.model_dump_json()}\n\n"
        f"Target total duration: {intent.target_duration_seconds}s.\n"
        "Produce the Storyboard."
    )

    storyboard = structured_call(
        model=cfg.model,
        max_tokens=cfg.max_tokens,
        system=SYSTEM,
        user_content=user_content,
        output_model=Storyboard,
    )
    return {**state, "storyboard": storyboard}
