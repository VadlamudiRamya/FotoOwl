"""
Shared state for the LangGraph pipeline.

Every node reads from and writes to a single PipelineState TypedDict.
All structured payloads (VideoIntent, ImageAnalysis, Storyboard, CompileResult)
are Pydantic models so LLM calls can use structured-output / tool-calling and
never need free-text parsing.
"""
from __future__ import annotations

from typing import TypedDict, Optional, Literal
from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# 3.2 — Structured intent, produced once, read by every downstream agent
# ---------------------------------------------------------------------------
class VideoIntent(BaseModel):
    pacing: Literal["slow", "moderate", "fast"] = Field(
        description="Overall cutting/pacing speed of the reel"
    )
    visual_style: Literal["cinematic", "upbeat", "corporate", "minimal", "documentary"] = Field(
        description="Dominant visual treatment requested"
    )
    caption_tone: Literal["minimal", "emotional", "bold", "professional", "playful"] = Field(
        description="Tone and density of on-screen text/captions"
    )
    transition_preference: Literal["crossfade", "hard-cut", "slide", "zoom", "subtle"] = Field(
        description="Preferred transition family between scenes"
    )
    color_treatment: Literal["warm", "cool", "neutral", "high-contrast", "desaturated"] = Field(
        default="neutral", description="Color grading direction implied by the prompt"
    )
    target_duration_seconds: int = Field(
        default=20, description="Rough target length of the reel in seconds"
    )
    rationale: str = Field(description="One-line justification for how the prompt mapped to this intent")


# ---------------------------------------------------------------------------
# Image Analyser output
# ---------------------------------------------------------------------------
class ImageAnalysisItem(BaseModel):
    filename: str
    description: str
    dominant_subjects: list[str]
    mood: str
    quality_score: float = Field(ge=0, le=1, description="Composition/sharpness/usability score")
    suggested_use: Literal["opener", "build", "climax", "closer", "skip"]


class ImageAnalysis(BaseModel):
    items: list[ImageAnalysisItem]


# ---------------------------------------------------------------------------
# Storyboard Writer output
# ---------------------------------------------------------------------------
class StoryboardScene(BaseModel):
    scene_id: str
    image_filename: str
    start_seconds: float
    duration_seconds: float
    caption: Optional[str] = None
    transition_in: Literal["crossfade", "hard-cut", "slide", "zoom", "subtle"]
    camera_motion: Literal["static", "ken-burns-in", "ken-burns-out", "pan-left", "pan-right"]


class Storyboard(BaseModel):
    title: str
    scenes: list[StoryboardScene]
    total_duration_seconds: float
    narrative_summary: str


# ---------------------------------------------------------------------------
# Compiler & Fixer output
# ---------------------------------------------------------------------------
class CompileError(BaseModel):
    message: str
    line: Optional[int] = None
    error_type: str


class CompileResult(BaseModel):
    success: bool
    errors: list[CompileError] = Field(default_factory=list)
    attempted_fix_summary: Optional[str] = None


# ---------------------------------------------------------------------------
# Pipeline-wide state
# ---------------------------------------------------------------------------
class PipelineState(TypedDict, total=False):
    # inputs
    image_dir: str
    user_prompt: str

    # stage outputs
    video_intent: VideoIntent
    image_analysis: ImageAnalysis
    storyboard: Storyboard
    remotion_script: str
    compile_result: CompileResult

    # control flow
    retry_count: int
    max_retries: int
    fix_context: Optional[str]
    status: Literal["running", "compiled", "rendered", "failed"]
    failure_reason: Optional[str]
    render_output_path: Optional[str]
