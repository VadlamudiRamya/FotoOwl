from __future__ import annotations
from pydantic import BaseModel, Field

from ..state import PipelineState
from ..llm_client import structured_call
from ..models import MODEL_ROUTING
from ..rag.vector_store import get_store

SYSTEM = (
    "You write a single self-contained Remotion React/TypeScript component file "
    "(Reel.tsx) implementing the given storyboard exactly: one Sequence per "
    "scene at the given frame offsets (30fps), Img with staticFile for each "
    "image, captions via AbsoluteFill, camera motion via interpolate+useCurrentFrame, "
    "and transitions per scene's transition_in. Use ONLY the patterns shown in "
    "the retrieved Remotion API snippets - do not invent APIs. Output must be "
    "valid, complete TSX with all imports."
)


class ScriptOutput(BaseModel):
    code: str = Field(description="The complete Reel.tsx file contents")
    notes: str = Field(description="Brief note on any storyboard fields you had to approximate")


def script_generator_node(state: PipelineState) -> PipelineState:
    storyboard = state["storyboard"]
    intent = state["video_intent"]
    cfg = MODEL_ROUTING["script_generator"]

    store = get_store()
    transitions = {s.transition_in for s in storyboard.scenes}
    motions = {s.camera_motion for s in storyboard.scenes}
    query = f"Sequence Img staticFile interpolate {' '.join(transitions)} {' '.join(motions)} caption AbsoluteFill"
    snippets = store.query_snippets(query, n_results=5)
    snippet_block = "\n---\n".join(snippets)

    fix_context = state.get("fix_context")
    prior_script = state.get("remotion_script")

    if fix_context and prior_script:
        user_content = (
            f"Video intent: {intent.model_dump_json()}\n\n"
            f"Storyboard: {storyboard.model_dump_json()}\n\n"
            f"The previous attempt at Reel.tsx FAILED to compile. Here is the "
            f"failing script:\n```tsx\n{prior_script}\n```\n\n"
            f"Compiler error + retrieved fix context:\n{fix_context}\n\n"
            f"Relevant Remotion API reference snippets:\n{snippet_block}\n\n"
            "Produce a corrected, complete Reel.tsx that fixes this specific "
            "error. Do not introduce unrelated changes."
        )
    else:
        user_content = (
            f"Video intent: {intent.model_dump_json()}\n\n"
            f"Storyboard: {storyboard.model_dump_json()}\n\n"
            f"Relevant Remotion API reference snippets:\n{snippet_block}\n\n"
            "Write Reel.tsx now."
        )

    out = structured_call(
        model=cfg.model,
        max_tokens=cfg.max_tokens,
        system=SYSTEM,
        user_content=user_content,
        output_model=ScriptOutput,
    )
    return {**state, "remotion_script": out.code}
