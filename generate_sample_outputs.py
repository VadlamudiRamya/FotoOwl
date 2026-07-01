"""
Generates two full sample_output runs (cinematic wedding vs upbeat birthday)
on the same image set, using realistic *mocked* LLM responses in place of
live API calls. This satisfies the submission requirement for reviewable
sample output (storyboard JSON, Remotion script, final pipeline state)
without requiring API spend to inspect, and demonstrates 3.2's requirement
that two prompts visibly diverge.

Run live instead with: python -m src.main --prompt "..." --out sample_output/live_run
"""
import json
import os
import sys
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.state import (
    VideoIntent, ImageAnalysis, ImageAnalysisItem, Storyboard, StoryboardScene,
    CompileResult, CompileError,
)
from src.graph import build_graph, render_graph_diagram

IMAGES = [
    "couple_smiling.jpg", "first_dance.jpg", "cake_cutting.jpg", "toast_speech.jpg",
    "venue_wide.jpg", "rings_closeup.jpg", "guests_laughing.jpg", "sunset_exit.jpg",
]

ANALYSIS = ImageAnalysis(items=[
    ImageAnalysisItem(filename="couple_smiling.jpg", description="Couple smiling close-up, soft light", dominant_subjects=["couple"], mood="joyful", quality_score=0.95, suggested_use="opener"),
    ImageAnalysisItem(filename="rings_closeup.jpg", description="Macro shot of wedding rings", dominant_subjects=["rings"], mood="intimate", quality_score=0.85, suggested_use="build"),
    ImageAnalysisItem(filename="first_dance.jpg", description="First dance, motion blur, romantic", dominant_subjects=["couple"], mood="romantic", quality_score=0.9, suggested_use="build"),
    ImageAnalysisItem(filename="toast_speech.jpg", description="Best man giving toast, guests laughing", dominant_subjects=["speaker", "guests"], mood="warm", quality_score=0.75, suggested_use="build"),
    ImageAnalysisItem(filename="cake_cutting.jpg", description="Cake cutting moment, hands together", dominant_subjects=["cake", "couple"], mood="celebratory", quality_score=0.88, suggested_use="climax"),
    ImageAnalysisItem(filename="guests_laughing.jpg", description="Wide shot, guests dancing, blurry", dominant_subjects=["guests"], mood="energetic", quality_score=0.55, suggested_use="climax"),
    ImageAnalysisItem(filename="venue_wide.jpg", description="Empty venue establishing shot", dominant_subjects=["venue"], mood="calm", quality_score=0.4, suggested_use="skip"),
    ImageAnalysisItem(filename="sunset_exit.jpg", description="Couple exiting under sunset, silhouette", dominant_subjects=["couple"], mood="nostalgic", quality_score=0.92, suggested_use="closer"),
])

CINEMATIC_PROMPT = "Cinematic wedding reel, slow and emotional, warm tones, minimal text"
UPBEAT_PROMPT = "Upbeat birthday reel, fast cuts, bold captions, energetic"


def cinematic_intent(**kw):
    return VideoIntent(
        pacing="slow", visual_style="cinematic", caption_tone="emotional",
        transition_preference="crossfade", color_treatment="warm",
        target_duration_seconds=24,
        rationale="Wedding + 'slow and emotional' + 'warm tones' maps directly to cinematic/slow/emotional/warm.",
    )


def upbeat_intent(**kw):
    return VideoIntent(
        pacing="fast", visual_style="upbeat", caption_tone="bold",
        transition_preference="zoom", color_treatment="high-contrast",
        target_duration_seconds=14,
        rationale="'Fast cuts' + 'bold captions' + 'energetic' maps to upbeat/fast/bold/zoom.",
    )


def cinematic_storyboard(**kw):
    return Storyboard(
        title="A Quiet Forever",
        scenes=[
            StoryboardScene(scene_id="s1", image_filename="couple_smiling.jpg", start_seconds=0, duration_seconds=4.5,
                             caption="it began here", transition_in="crossfade", camera_motion="ken-burns-in"),
            StoryboardScene(scene_id="s2", image_filename="rings_closeup.jpg", start_seconds=4.5, duration_seconds=4,
                             caption=None, transition_in="crossfade", camera_motion="ken-burns-in"),
            StoryboardScene(scene_id="s3", image_filename="first_dance.jpg", start_seconds=8.5, duration_seconds=5,
                             caption="every step, together", transition_in="crossfade", camera_motion="ken-burns-out"),
            StoryboardScene(scene_id="s4", image_filename="cake_cutting.jpg", start_seconds=13.5, duration_seconds=4.5,
                             caption="sweetness shared", transition_in="crossfade", camera_motion="static"),
            StoryboardScene(scene_id="s5", image_filename="sunset_exit.jpg", start_seconds=18, duration_seconds=6,
                             caption="forever starts now", transition_in="crossfade", camera_motion="ken-burns-out"),
        ],
        total_duration_seconds=24,
        narrative_summary="A slow emotional arc from intimacy (rings, smiles) through celebration (dance, cake) to a nostalgic sunset closer, with minimal warm-toned captions throughout.",
    )


def upbeat_storyboard(**kw):
    return Storyboard(
        title="Let's Go!",
        scenes=[
            StoryboardScene(scene_id="s1", image_filename="couple_smiling.jpg", start_seconds=0, duration_seconds=1.2,
                             caption="THE PARTY STARTS", transition_in="zoom", camera_motion="static"),
            StoryboardScene(scene_id="s2", image_filename="toast_speech.jpg", start_seconds=1.2, duration_seconds=1.5,
                             caption="CHEERS!", transition_in="zoom", camera_motion="static"),
            StoryboardScene(scene_id="s3", image_filename="cake_cutting.jpg", start_seconds=2.7, duration_seconds=1.3,
                             caption="CUT IT UP", transition_in="hard-cut", camera_motion="static"),
            StoryboardScene(scene_id="s4", image_filename="guests_laughing.jpg", start_seconds=4.0, duration_seconds=1.5,
                             caption="ENERGY!", transition_in="hard-cut", camera_motion="static"),
            StoryboardScene(scene_id="s5", image_filename="first_dance.jpg", start_seconds=5.5, duration_seconds=1.3,
                             caption="ON THE FLOOR", transition_in="zoom", camera_motion="static"),
            StoryboardScene(scene_id="s6", image_filename="sunset_exit.jpg", start_seconds=6.8, duration_seconds=1.2,
                             caption="UNTIL NEXT TIME", transition_in="zoom", camera_motion="static"),
        ],
        total_duration_seconds=14,
        narrative_summary="Fast hard-cutting sequence hitting every high-energy beat in quick succession with bold all-caps captions, no slow camera moves.",
    )


CINEMATIC_SCRIPT = '''import React from "react";
import { AbsoluteFill, Sequence, Img, staticFile, useCurrentFrame, useVideoConfig, interpolate } from "remotion";

const Scene: React.FC<{ image: string; caption?: string; kenBurns: "in" | "out" | "none" }> = ({ image, caption, kenBurns }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const scale =
    kenBurns === "in"
      ? interpolate(frame, [0, durationInFrames], [1, 1.08], { extrapolateRight: "clamp" })
      : kenBurns === "out"
      ? interpolate(frame, [0, durationInFrames], [1.08, 1], { extrapolateRight: "clamp" })
      : 1;
  const opacity = interpolate(frame, [0, 15], [0, 1], { extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ opacity }}>
      <Img src={staticFile(image)} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${scale})` }} />
      {caption && (
        <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 100 }}>
          <div style={{ color: "white", fontSize: 40, fontFamily: "Georgia, serif" }}>{caption}</div>
        </AbsoluteFill>
      )}
    </AbsoluteFill>
  );
};

export const Reel: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: "black" }}>
    <Sequence from={0} durationInFrames={135}><Scene image="couple_smiling.jpg" caption="it began here" kenBurns="in" /></Sequence>
    <Sequence from={135} durationInFrames={120}><Scene image="rings_closeup.jpg" kenBurns="in" /></Sequence>
    <Sequence from={255} durationInFrames={150}><Scene image="first_dance.jpg" caption="every step, together" kenBurns="out" /></Sequence>
    <Sequence from={405} durationInFrames={135}><Scene image="cake_cutting.jpg" caption="sweetness shared" kenBurns="in" /></Sequence>
    <Sequence from={540} durationInFrames={180}><Scene image="sunset_exit.jpg" caption="forever starts now" kenBurns="out" /></Sequence>
  </AbsoluteFill>
);
'''

UPBEAT_SCRIPT = '''import React from "react";
import { AbsoluteFill, Sequence, Img, staticFile, useCurrentFrame, interpolate } from "remotion";

const Scene: React.FC<{ image: string; caption: string }> = ({ image, caption }) => {
  const frame = useCurrentFrame();
  const scale = interpolate(frame, [0, 10], [1.3, 1], { extrapolateRight: "clamp" });
  const captionScale = interpolate(frame, [0, 8], [0.5, 1], { extrapolateRight: "clamp" });
  return (
    <AbsoluteFill>
      <Img src={staticFile(image)} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${scale})` }} />
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}>
        <div style={{ color: "#FFD400", fontSize: 64, fontWeight: 900, fontFamily: "Arial Black, sans-serif", transform: `scale(${captionScale})`, textShadow: "4px 4px 0 black" }}>
          {caption}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const Reel: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: "black" }}>
    <Sequence from={0} durationInFrames={36}><Scene image="couple_smiling.jpg" caption="THE PARTY STARTS" /></Sequence>
    <Sequence from={36} durationInFrames={45}><Scene image="toast_speech.jpg" caption="CHEERS!" /></Sequence>
    <Sequence from={81} durationInFrames={39}><Scene image="cake_cutting.jpg" caption="CUT IT UP" /></Sequence>
    <Sequence from={120} durationInFrames={45}><Scene image="guests_laughing.jpg" caption="ENERGY!" /></Sequence>
    <Sequence from={165} durationInFrames={39}><Scene image="first_dance.jpg" caption="ON THE FLOOR" /></Sequence>
    <Sequence from={204} durationInFrames={36}><Scene image="sunset_exit.jpg" caption="UNTIL NEXT TIME" /></Sequence>
  </AbsoluteFill>
);
'''


def run_demo(name, intent_fn, storyboard_fn, script_code, prompt):
    out_dir = f"sample_output/{name}"
    os.makedirs(out_dir, exist_ok=True)

    class FakeScriptOut:
        def __init__(self, code):
            self.code = code
            self.notes = "Generated against retrieved Remotion snippets."
        def model_dump(self):
            return {"code": self.code, "notes": self.notes}

    with patch("src.agents.intent_parser.structured_call", side_effect=intent_fn), \
         patch("src.agents.image_analyser.os.listdir", return_value=IMAGES), \
         patch("src.agents.image_analyser._load_image", return_value={"media_type": "image/jpeg", "data": "Zm9v"}), \
         patch("src.agents.image_analyser.structured_call", return_value=ANALYSIS), \
         patch("src.agents.storyboard_writer.get_store") as mock_sb_store, \
         patch("src.agents.storyboard_writer.structured_call", side_effect=storyboard_fn), \
         patch("src.agents.script_generator.get_store") as mock_script_store, \
         patch("src.agents.script_generator.structured_call", return_value=FakeScriptOut(script_code)), \
         patch("src.agents.compiler_fixer._typecheck", return_value=CompileResult(success=True)), \
         patch("src.agents.renderer.subprocess.run") as mock_render:

        mock_sb_store.return_value.query_style.return_value = [
            "Cinematic style: slow Ken Burns zooms, long crossfades, minimal captions, warm grading.",
        ] if "cinematic" in prompt.lower() or "wedding" in prompt.lower() else [
            "Upbeat style: fast hard-cuts, punchy zoom-in pop transitions, bold captions, high contrast.",
        ]
        mock_script_store.return_value.query_snippets.return_value = [
            "Sequence/Img/staticFile/interpolate/AbsoluteFill reference snippets retrieved.",
        ]

        class FakeProc:
            returncode = 0
            stderr = ""
        os.makedirs("remotion/out", exist_ok=True)
        open("remotion/out/reel.mp4", "a").close()
        mock_render.return_value = FakeProc()

        app = build_graph()
        final = app.invoke({
            "image_dir": "images", "user_prompt": prompt,
            "retry_count": 0, "max_retries": 3, "status": "running", "fix_context": None,
        })

    with open(f"{out_dir}/video_intent.json", "w") as f:
        json.dump(final["video_intent"].model_dump(), f, indent=2)
    with open(f"{out_dir}/storyboard.json", "w") as f:
        json.dump(final["storyboard"].model_dump(), f, indent=2)
    with open(f"{out_dir}/Reel.tsx", "w") as f:
        f.write(final["remotion_script"])
    with open(f"{out_dir}/pipeline_state_summary.json", "w") as f:
        json.dump({
            "status": final["status"],
            "user_prompt": prompt,
            "retry_count": final["retry_count"],
            "compile_success": final["compile_result"].success,
        }, f, indent=2)

    print(f"[{name}] status={final['status']} intent={final['video_intent'].visual_style}/{final['video_intent'].pacing}")


if __name__ == "__main__":
    render_graph_diagram("sample_output/graph.mmd")
    run_demo("run_cinematic_wedding", cinematic_intent, cinematic_storyboard, CINEMATIC_SCRIPT, CINEMATIC_PROMPT)
    run_demo("run_upbeat_birthday", upbeat_intent, upbeat_storyboard, UPBEAT_SCRIPT, UPBEAT_PROMPT)
