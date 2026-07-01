"""
Entry point: python -m src.main --images images/ --prompt "..." [--out sample_output]

Runs the full LangGraph pipeline and writes the storyboard JSON, generated
Remotion script, and final pipeline state to disk so the run is reviewable
without re-executing it.
"""
from __future__ import annotations

import argparse
import json
import os

from .graph import build_graph, render_graph_diagram
from .state import PipelineState


def _state_to_jsonable(state: PipelineState) -> dict:
    out = {}
    for k, v in state.items():
        if hasattr(v, "model_dump"):
            out[k] = v.model_dump()
        elif isinstance(v, list) and v and hasattr(v[0], "model_dump"):
            out[k] = [item.model_dump() for item in v]
        else:
            out[k] = v
    return out


def run(image_dir: str, prompt: str, out_dir: str, max_retries: int = 3) -> PipelineState:
    os.makedirs(out_dir, exist_ok=True)
    render_graph_diagram(os.path.join(out_dir, "graph.mmd"))

    app = build_graph()
    initial_state: PipelineState = {
        "image_dir": image_dir,
        "user_prompt": prompt,
        "retry_count": 0,
        "max_retries": max_retries,
        "status": "running",
        "fix_context": None,
    }

    final_state = app.invoke(initial_state)

    if "storyboard" in final_state:
        with open(os.path.join(out_dir, "storyboard.json"), "w") as f:
            json.dump(final_state["storyboard"].model_dump(), f, indent=2)

    if "remotion_script" in final_state:
        with open(os.path.join(out_dir, "Reel.tsx"), "w") as f:
            f.write(final_state["remotion_script"])

    with open(os.path.join(out_dir, "pipeline_state.json"), "w") as f:
        json.dump(_state_to_jsonable(final_state), f, indent=2, default=str)

    return final_state


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--images", default="images")
    parser.add_argument("--prompt", required=True)
    parser.add_argument("--out", default="sample_output")
    parser.add_argument("--max-retries", type=int, default=3)
    args = parser.parse_args()

    final_state = run(args.images, args.prompt, args.out, args.max_retries)
    print(f"Pipeline finished with status: {final_state.get('status')}")
    if final_state.get("status") == "failed":
        print(f"Failure reason: {final_state.get('failure_reason')}")
    elif final_state.get("status") == "rendered":
        print(f"Video rendered at: {final_state.get('render_output_path')}")


if __name__ == "__main__":
    main()
