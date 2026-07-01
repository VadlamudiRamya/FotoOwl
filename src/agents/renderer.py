from __future__ import annotations
import os
import subprocess

from ..state import PipelineState

REMOTION_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "remotion"))
OUTPUT_PATH = os.path.join(REMOTION_DIR, "out", "reel.mp4")


def renderer_node(state: PipelineState) -> PipelineState:
    os.makedirs(os.path.join(REMOTION_DIR, "out"), exist_ok=True)
    try:
        proc = subprocess.run(
            [
                "npx", "--prefix", REMOTION_DIR,
                "remotion", "render",
                "src/index.tsx", "Reel", "out/reel.mp4",
            ],
            cwd=REMOTION_DIR,
            capture_output=True,
            text=True,
            timeout=300,
        )
        if proc.returncode == 0 and os.path.exists(OUTPUT_PATH):
            return {**state, "status": "rendered", "render_output_path": OUTPUT_PATH}
        stderr_tail = proc.stderr[-1500:] if proc.stderr else proc.stdout[-1500:]
        return {
            **state,
            "status": "failed",
            "failure_reason": f"Render failed (exit {proc.returncode}): {stderr_tail}",
        }
    except (FileNotFoundError, subprocess.TimeoutExpired) as e:
        return {
            **state,
            "status": "failed",
            "failure_reason": f"Render environment unavailable: {e}",
        }
