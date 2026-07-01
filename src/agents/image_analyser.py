from __future__ import annotations
import base64
import mimetypes
import os

from ..state import PipelineState, ImageAnalysis
from ..llm_client import structured_call
from ..models import MODEL_ROUTING

SYSTEM = (
    "You are a photo editor for event reels. Analyse the provided images and, "
    "for each one, describe its content, mood, dominant subjects, a 0-1 quality "
    "score for usability in a highlight reel, and the best narrative role for it "
    "(opener/build/climax/closer/skip). The requested video intent should inform "
    "which images you'd weight as more usable, but you must return all images."
)


def _load_image(path: str) -> dict:
    media_type = mimetypes.guess_type(path)[0] or "image/jpeg"
    with open(path, "rb") as f:
        data = base64.b64encode(f.read()).decode("utf-8")
    return {"media_type": media_type, "data": data}


def image_analyser_node(state: PipelineState) -> PipelineState:
    image_dir = state["image_dir"]
    filenames = sorted(
        f for f in os.listdir(image_dir) if f.lower().endswith((".jpg", ".jpeg", ".png", ".webp"))
    )
    images = [_load_image(os.path.join(image_dir, f)) for f in filenames]

    intent = state["video_intent"]
    cfg = MODEL_ROUTING["image_analyser"]

    listing = "\n".join(f"{i+1}. {fn}" for i, fn in enumerate(filenames))
    analysis = structured_call(
        model=cfg.model,
        max_tokens=cfg.max_tokens,
        system=SYSTEM,
        user_content=(
            f"Video intent: {intent.model_dump_json()}\n\n"
            f"Images (in order shown below, matched to filenames):\n{listing}\n\n"
            "Return one ImageAnalysisItem per image, using the exact filenames above."
        ),
        output_model=ImageAnalysis,
        images=images,
    )
    return {**state, "image_analysis": analysis}
