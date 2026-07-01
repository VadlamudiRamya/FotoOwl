from unittest.mock import patch
from src.agents.intent_parser import intent_parser_node


def _fake_structured_call(*, model, max_tokens, system, user_content, output_model, images=None):
    if "wedding" in user_content.lower() or "cinematic" in user_content.lower():
        return output_model(
            pacing="slow", visual_style="cinematic", caption_tone="emotional",
            transition_preference="crossfade", color_treatment="warm",
            target_duration_seconds=20, rationale="cinematic wedding cue detected",
        )
    return output_model(
        pacing="fast", visual_style="upbeat", caption_tone="bold",
        transition_preference="zoom", color_treatment="high-contrast",
        target_duration_seconds=15, rationale="upbeat birthday cue detected",
    )


@patch("src.agents.intent_parser.structured_call", side_effect=_fake_structured_call)
def test_intent_parser_differentiates_prompts(mock_call):
    state_wedding = {"user_prompt": "Cinematic wedding reel, slow and emotional, warm tones"}
    state_birthday = {"user_prompt": "Upbeat birthday reel, fast cuts, bold captions"}

    out1 = intent_parser_node(state_wedding)
    out2 = intent_parser_node(state_birthday)

    assert out1["video_intent"].pacing == "slow"
    assert out1["video_intent"].visual_style == "cinematic"
    assert out2["video_intent"].pacing == "fast"
    assert out2["video_intent"].visual_style == "upbeat"
    # The two prompts must yield meaningfully different intents.
    assert out1["video_intent"] != out2["video_intent"]
