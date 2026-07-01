from unittest.mock import patch
from src.agents.storyboard_writer import storyboard_writer_node


def _fake_structured_call(*, model, max_tokens, system, user_content, output_model, images=None):
    # Simulate the model reading the (skip-flagged) low-quality image out of
    # the storyboard - i.e. it should select a SUBSET, not all images.
    from src.state import Storyboard, StoryboardScene
    return Storyboard(
        title="Test Reel",
        scenes=[
            StoryboardScene(
                scene_id="s1", image_filename="a.jpg", start_seconds=0, duration_seconds=4,
                caption="great start", transition_in="crossfade", camera_motion="ken-burns-in",
            ),
            StoryboardScene(
                scene_id="s2", image_filename="b.jpg", start_seconds=4, duration_seconds=4,
                caption="big moment", transition_in="crossfade", camera_motion="static",
            ),
        ],
        total_duration_seconds=8,
        narrative_summary="opener to climax, low-quality image dropped",
    )


@patch("src.agents.storyboard_writer.get_store")
@patch("src.agents.storyboard_writer.structured_call", side_effect=_fake_structured_call)
def test_storyboard_selects_subset_of_images(mock_call, mock_store, sample_intent_cinematic, sample_image_analysis):
    mock_store.return_value.query_style.return_value = ["Cinematic style: slow zooms, minimal captions."]

    state = {"video_intent": sample_intent_cinematic, "image_analysis": sample_image_analysis}
    out = storyboard_writer_node(state)

    used_filenames = {s.image_filename for s in out["storyboard"].scenes}
    all_filenames = {item.filename for item in sample_image_analysis.items}

    assert used_filenames.issubset(all_filenames)
    assert used_filenames != all_filenames, "storyboard should not be forced to use every image"
    assert "c.jpg" not in used_filenames  # the low-quality / skip-flagged image
