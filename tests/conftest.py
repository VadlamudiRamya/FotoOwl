import os
import sys
import tempfile
import pytest
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.state import VideoIntent, ImageAnalysis, ImageAnalysisItem, Storyboard, StoryboardScene


@pytest.fixture
def temp_image_dir():
    with tempfile.TemporaryDirectory() as d:
        for i, name in enumerate(["a.jpg", "b.jpg", "c.jpg"]):
            img = Image.new("RGB", (64, 64), color=(i * 40, 100, 200))
            img.save(os.path.join(d, name))
        yield d


@pytest.fixture
def sample_intent_cinematic():
    return VideoIntent(
        pacing="slow",
        visual_style="cinematic",
        caption_tone="emotional",
        transition_preference="crossfade",
        color_treatment="warm",
        target_duration_seconds=20,
        rationale="Cinematic wedding reel requested -> slow, emotional, warm.",
    )


@pytest.fixture
def sample_intent_upbeat():
    return VideoIntent(
        pacing="fast",
        visual_style="upbeat",
        caption_tone="bold",
        transition_preference="zoom",
        color_treatment="high-contrast",
        target_duration_seconds=15,
        rationale="Upbeat birthday reel requested -> fast, bold, energetic.",
    )


@pytest.fixture
def sample_image_analysis():
    return ImageAnalysis(
        items=[
            ImageAnalysisItem(
                filename="a.jpg", description="couple smiling", dominant_subjects=["couple"],
                mood="joyful", quality_score=0.9, suggested_use="opener",
            ),
            ImageAnalysisItem(
                filename="b.jpg", description="cutting cake", dominant_subjects=["cake"],
                mood="celebratory", quality_score=0.8, suggested_use="climax",
            ),
            ImageAnalysisItem(
                filename="c.jpg", description="blurry hallway", dominant_subjects=[],
                mood="neutral", quality_score=0.2, suggested_use="skip",
            ),
        ]
    )


@pytest.fixture
def sample_storyboard():
    return Storyboard(
        title="A Joyful Day",
        scenes=[
            StoryboardScene(
                scene_id="s1", image_filename="a.jpg", start_seconds=0, duration_seconds=4,
                caption="forever starts here", transition_in="crossfade", camera_motion="ken-burns-in",
            ),
            StoryboardScene(
                scene_id="s2", image_filename="b.jpg", start_seconds=4, duration_seconds=4,
                caption="sweet moments", transition_in="crossfade", camera_motion="static",
            ),
        ],
        total_duration_seconds=8,
        narrative_summary="A short emotional arc from meeting to celebration.",
    )
